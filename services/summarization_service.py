"""
services/summarization_service.py
-----------------------------------
Multi-step AI summarization pipeline using OpenAI API.

Pipeline:
  1. Chunk text
  2. Summarize each chunk individually (map phase)
  3. Merge chunk summaries into a single combined summary
  4. Generate final structured output with all requested formats

Supports:
  - Concise / Detailed / Bullet / Keywords / Key Insights / Action Items
  - Configurable summary length (short / medium / long)
  - Multilingual output
  - Async execution
  - Chat-with-PDF via conversational context
"""

import os
import asyncio
import logging
import json
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict

from services.chunking_service import chunk_text, DEFAULT_CHUNK_TOKENS
from utils.text_utils import sanitize_text, truncate_text, detect_language_hint

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class SummaryResult:
    """Structured output from the summarization pipeline."""
    concise_summary: str = ""
    detailed_summary: str = ""
    bullet_points: List[str] = field(default_factory=list)
    key_insights: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    action_items: List[str] = field(default_factory=list)
    word_count: int = 0
    page_count: int = 0
    chunk_count: int = 0
    language: str = "English"
    model_used: str = ""
    processing_time_sec: float = 0.0
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# ---------------------------------------------------------------------------
# OpenAI client helper
# ---------------------------------------------------------------------------

def _get_openai_client(api_key_override: Optional[str] = None):
    """Return an AsyncOpenAI client using the provided API key or fallback to env."""
    try:
        from openai import AsyncOpenAI
        api_key = api_key_override or os.getenv("OPENAI_API_KEY", "")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is not set in the environment and no override provided.")
        return AsyncOpenAI(api_key=api_key)
    except ImportError:
        raise RuntimeError("openai package is not installed. Run: pip install openai")


# ---------------------------------------------------------------------------
# System prompts
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are an expert AI document summarizer.
Analyze the provided content carefully and produce:
1. A concise summary
2. Key insights
3. Important facts
4. Bullet-point takeaways
5. Keywords/topics
Keep the output clean, factual, and easy to understand."""

CHUNK_SUMMARY_PROMPT = """Summarize the following section of a larger document concisely.
Focus on the key points, facts, and important information.
Return a clear paragraph summary."""

FINAL_SUMMARY_PROMPT_TEMPLATE = """
You are an expert AI document summarizer. Based on the following combined content from a document,
produce a comprehensive structured analysis. Output ONLY valid JSON with exactly these keys:

{{
  "concise_summary": "A 2-4 sentence concise overview of the entire document.",
  "detailed_summary": "A thorough multi-paragraph detailed explanation covering main topics, arguments, and conclusions.",
  "bullet_points": ["Key point 1", "Key point 2", "Key point 3", "...up to 10 bullets"],
  "key_insights": ["Insight 1", "Insight 2", "...up to 6 insights"],
  "keywords": ["keyword1", "keyword2", "...up to 15 keywords"],
  "action_items": ["Action 1", "Action 2", "...list of recommended actions if any, empty list if none"]
}}

{length_instruction}
{language_instruction}

System guidance: {system_prompt}

Document content:
{content}
"""

LENGTH_INSTRUCTIONS = {
    "short": "Keep summaries brief. Concise summary: 2 sentences. Detailed: 2-3 paragraphs. Bullets: max 5.",
    "medium": "Provide balanced summaries. Concise: 3-4 sentences. Detailed: 4-5 paragraphs. Bullets: max 8.",
    "long": "Be thorough and comprehensive. Concise: 4-5 sentences. Detailed: 6+ paragraphs. Bullets: up to 12.",
}


# ---------------------------------------------------------------------------
# Core summarization functions
# ---------------------------------------------------------------------------

async def _call_openai(
    client,
    messages: List[Dict[str, str]],
    model: str = "gpt-3.5-turbo",
    temperature: float = 0.3,
    max_tokens: int = 1500,
) -> str:
    """Make a single async call to the OpenAI chat completions API."""
    try:
        response = await client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content or ""
    except Exception as e:
        error_msg = str(e)
        logger.error(f"OpenAI API call failed: {error_msg}")

        # Classify error type
        if "rate_limit" in error_msg.lower():
            raise RuntimeError("OpenAI rate limit reached. Please try again in a moment.")
        elif "insufficient_quota" in error_msg.lower() or "quota" in error_msg.lower():
            raise RuntimeError("OpenAI API quota exceeded. Please check your billing settings.")
        elif "invalid_api_key" in error_msg.lower():
            raise RuntimeError("Invalid OpenAI API key. Please check your .env configuration.")
        elif "context_length" in error_msg.lower() or "maximum context" in error_msg.lower():
            raise RuntimeError("Document too large for the selected model. Try a shorter document.")
        else:
            raise RuntimeError(f"OpenAI API error: {error_msg}")


async def _summarize_chunk(client, chunk: str, model: str, chunk_index: int) -> str:
    """Summarize a single text chunk."""
    messages = [
        {"role": "system", "content": CHUNK_SUMMARY_PROMPT},
        {"role": "user", "content": f"Chunk {chunk_index + 1}:\n\n{chunk}"},
    ]
    try:
        summary = await _call_openai(client, messages, model=model, max_tokens=600)
        logger.debug(f"Chunk {chunk_index + 1} summarized: {len(summary)} chars")
        return summary
    except Exception as e:
        logger.warning(f"Could not summarize chunk {chunk_index + 1}: {e}")
        return chunk[:500] + "..."  # Fallback: use raw beginning


async def _summarize_chunks_parallel(
    client, chunks: List[str], model: str, max_concurrent: int = 3
) -> List[str]:
    """
    Summarize all chunks in parallel, respecting a concurrency limit
    to avoid rate limit errors.
    """
    semaphore = asyncio.Semaphore(max_concurrent)

    async def bounded_summarize(chunk: str, idx: int) -> str:
        async with semaphore:
            return await _summarize_chunk(client, chunk, model, idx)

    tasks = [bounded_summarize(chunk, i) for i, chunk in enumerate(chunks)]
    summaries = await asyncio.gather(*tasks, return_exceptions=False)
    return list(summaries)


def _parse_json_response(response: str) -> Dict[str, Any]:
    """
    Parse the JSON response from the final summarization call.
    Handles markdown code fences and minor JSON formatting issues.
    """
    # Strip markdown code fences
    cleaned = re.sub(r"```(?:json)?\s*", "", response).replace("```", "").strip()

    # Try direct parse
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Try to find JSON object in response
    json_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass

    # Fallback: return raw text in concise_summary
    logger.warning("Could not parse JSON response; falling back to raw text.")
    return {
        "concise_summary": cleaned[:1000],
        "detailed_summary": cleaned,
        "bullet_points": [],
        "key_insights": [],
        "keywords": [],
        "action_items": [],
    }


async def summarize_text(
    text: str,
    page_count: int = 0,
    length: str = "medium",
    language: str = "auto",
    model: str = "gpt-3.5-turbo",
    chunk_tokens: int = DEFAULT_CHUNK_TOKENS,
    api_key: Optional[str] = None,
) -> SummaryResult:
    """
    Main entry point for the summarization pipeline.

    Args:
        text: Sanitized full document text.
        page_count: Number of pages in the source PDF.
        length: Summary verbosity — 'short', 'medium', or 'long'.
        language: Output language. 'auto' detects from document content.
        model: OpenAI model name (e.g. 'gpt-3.5-turbo', 'gpt-4o').
        chunk_tokens: Max tokens per chunk.

    Returns:
        SummaryResult with all summary fields populated.
    """
    import time
    start_time = time.time()

    result = SummaryResult(
        word_count=len(text.split()),
        page_count=page_count,
        model_used=model,
    )

    # --- Text validation ---
    text = sanitize_text(text)
    if not text.strip():
        result.warnings.append("Empty document text provided.")
        result.concise_summary = "No readable text found in this document."
        return result

    # Safety truncation
    text = truncate_text(text, max_chars=120_000)

    # --- Language detection ---
    detected_lang = detect_language_hint(text)
    if language == "auto":
        result.language = detected_lang
    else:
        result.language = language

    # Language instruction for the prompt
    if result.language and result.language not in ("English", "auto"):
        language_instruction = f"Respond in {result.language} language."
    else:
        language_instruction = "Respond in English."

    length_instruction = LENGTH_INSTRUCTIONS.get(length, LENGTH_INSTRUCTIONS["medium"])
    client = _get_openai_client(api_key_override=api_key)

    # --- Step 1: Chunk the text ---
    chunks = chunk_text(text, chunk_tokens=chunk_tokens)
    result.chunk_count = len(chunks)
    logger.info(f"Processing {len(chunks)} chunks with model {model}")

    # --- Step 2: Summarize chunks (Map phase) ---
    if len(chunks) > 1:
        logger.info("Summarizing individual chunks...")
        chunk_summaries = await _summarize_chunks_parallel(client, chunks, model)
        combined_text = "\n\n---\n\n".join(chunk_summaries)
        logger.info(f"Chunk summaries combined: {len(combined_text)} chars")
    else:
        # Single chunk — use directly
        combined_text = chunks[0]

    # --- Step 3: Generate final structured summary ---
    logger.info("Generating final structured summary...")
    final_prompt = FINAL_SUMMARY_PROMPT_TEMPLATE.format(
        length_instruction=length_instruction,
        language_instruction=language_instruction,
        system_prompt=SYSTEM_PROMPT,
        content=combined_text,
    )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": final_prompt},
    ]

    # Use more tokens for longer summaries
    max_tokens_map = {"short": 1000, "medium": 1800, "long": 2500}
    max_out = max_tokens_map.get(length, 1800)

    raw_response = await _call_openai(client, messages, model=model, max_tokens=max_out)
    parsed = _parse_json_response(raw_response)

    # --- Step 4: Populate result ---
    result.concise_summary = parsed.get("concise_summary", "")
    result.detailed_summary = parsed.get("detailed_summary", "")

    # Normalize list fields
    for list_field in ("bullet_points", "key_insights", "keywords", "action_items"):
        val = parsed.get(list_field, [])
        if isinstance(val, list):
            setattr(result, list_field, [str(v).strip() for v in val if str(v).strip()])
        elif isinstance(val, str) and val.strip():
            setattr(result, list_field, [val.strip()])

    result.processing_time_sec = round(time.time() - start_time, 2)
    logger.info(f"Summarization complete in {result.processing_time_sec}s")
    return result


# ---------------------------------------------------------------------------
# Chat with PDF
# ---------------------------------------------------------------------------

async def chat_with_pdf(
    question: str,
    context: str,
    conversation_history: Optional[List[Dict[str, str]]] = None,
    model: str = "gpt-3.5-turbo",
    api_key: Optional[str] = None,
) -> str:
    """
    Answer a user question about a PDF document.

    Args:
        question: User's question.
        context: Extracted PDF text (will be truncated if needed).
        conversation_history: Previous messages in the conversation.
        model: OpenAI model to use.

    Returns:
        Assistant's answer as a string.
    """
    if not question.strip():
        return "Please ask a question about the document."

    client = _get_openai_client(api_key_override=api_key)

    # Truncate context to avoid token overflow
    context = sanitize_text(context)
    context = truncate_text(context, max_chars=8000)

    system_msg = {
        "role": "system",
        "content": (
            "You are an AI assistant that answers questions about documents. "
            "Use the provided document context to answer accurately. "
            "If the answer is not in the document, say so clearly. "
            "Be concise and helpful.\n\n"
            f"Document context:\n{context}"
        ),
    }

    messages = [system_msg]

    # Add conversation history
    if conversation_history:
        messages.extend(conversation_history[-8:])  # Last 4 exchanges (8 msgs)

    messages.append({"role": "user", "content": question})

    try:
        answer = await _call_openai(client, messages, model=model, max_tokens=800)
        return answer
    except Exception as e:
        return f"I couldn't process your question: {str(e)}"
