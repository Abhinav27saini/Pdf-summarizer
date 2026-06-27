"""
services/chunking_service.py
-----------------------------
Token-aware text chunking that:
  - Respects tiktoken token limits
  - Preserves paragraph boundaries
  - Avoids mid-sentence cuts
  - Supports configurable chunk size and overlap
"""

import re
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)

# Default chunk configuration
DEFAULT_CHUNK_TOKENS = 2000    # Max tokens per chunk
DEFAULT_OVERLAP_TOKENS = 200   # Overlap between consecutive chunks
DEFAULT_MODEL_ENCODING = "cl100k_base"  # GPT-4 / GPT-3.5-turbo compatible


_TOKENIZER_CACHE = {}

def get_tokenizer(encoding_name: str = DEFAULT_MODEL_ENCODING):
    """Load tiktoken encoder, falling back to word-count estimation."""
    if encoding_name in _TOKENIZER_CACHE:
        return _TOKENIZER_CACHE[encoding_name]
    try:
        import tiktoken
        tokenizer = tiktoken.get_encoding(encoding_name)
        _TOKENIZER_CACHE[encoding_name] = tokenizer
        return tokenizer
    except ImportError:
        logger.warning("tiktoken not installed; using word-count fallback for chunking.")
        _TOKENIZER_CACHE[encoding_name] = None
        return None
    except Exception as e:
        logger.warning(f"Could not load tiktoken encoder '{encoding_name}': {e}")
        _TOKENIZER_CACHE[encoding_name] = None
        return None


def count_tokens(text: str, tokenizer) -> int:
    """Count tokens in text using tokenizer, or estimate via word count."""
    if tokenizer is None:
        # Rough estimate: ~0.75 tokens per word
        return int(len(text.split()) * 1.33)
    return len(tokenizer.encode(text))


def split_into_paragraphs(text: str) -> List[str]:
    """
    Split text into paragraph units.
    Tries double-newline splits first; falls back to single newlines.
    """
    # Primary split: double newlines (paragraph breaks)
    paragraphs = re.split(r"\n\s*\n", text)

    result = []
    for para in paragraphs:
        para = para.strip()
        if para:
            result.append(para)

    return result


def split_paragraph_into_sentences(para: str) -> List[str]:
    """
    Split a paragraph into sentences using a simple regex.
    Preserves the structure for reconstruction.
    """
    # Split on sentence endings: period, exclamation, question mark
    # Followed by whitespace and capital letter (or end of string)
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z\"])", para)
    return [s.strip() for s in sentences if s.strip()]


def chunk_text(
    text: str,
    chunk_tokens: int = DEFAULT_CHUNK_TOKENS,
    overlap_tokens: int = DEFAULT_OVERLAP_TOKENS,
    encoding_name: str = DEFAULT_MODEL_ENCODING,
) -> List[str]:
    """
    Split text into overlapping chunks that respect token limits
    and paragraph/sentence boundaries.

    Args:
        text: The full extracted text to chunk.
        chunk_tokens: Maximum tokens per chunk.
        overlap_tokens: Token overlap between adjacent chunks.
        encoding_name: tiktoken encoding to use.

    Returns:
        List of text chunks.
    """
    if not text or not text.strip():
        return []

    tokenizer = get_tokenizer(encoding_name)
    total_tokens = count_tokens(text, tokenizer)
    logger.info(f"Total tokens: {total_tokens} | Chunk size: {chunk_tokens} | Overlap: {overlap_tokens}")

    # If whole text fits in one chunk, return as-is
    if total_tokens <= chunk_tokens:
        return [text.strip()]

    paragraphs = split_into_paragraphs(text)
    chunks: List[str] = []
    current_chunk_parts: List[str] = []
    current_tokens = 0
    overlap_buffer: List[str] = []

    for para in paragraphs:
        para_tokens = count_tokens(para, tokenizer)

        # If the paragraph is larger than the chunk limit, split it by sentences
        if para_tokens > chunk_tokens:
            sentences = split_paragraph_into_sentences(para)
            for sent in sentences:
                sent_tokens = count_tokens(sent, tokenizer)

                if current_tokens + sent_tokens > chunk_tokens and current_chunk_parts:
                    # Finalize current chunk
                    chunk_text_str = "\n\n".join(current_chunk_parts)
                    chunks.append(chunk_text_str)
                    logger.debug(f"Chunk {len(chunks)}: {current_tokens} tokens")

                    # Build overlap buffer from the end of the current chunk
                    overlap_buffer, overlap_tokens_count = _build_overlap_buffer(
                        current_chunk_parts, overlap_tokens, tokenizer
                    )
                    current_chunk_parts = overlap_buffer.copy()
                    current_tokens = overlap_tokens_count

                current_chunk_parts.append(sent)
                current_tokens += sent_tokens
        else:
            # Normal paragraph
            if current_tokens + para_tokens > chunk_tokens and current_chunk_parts:
                # Finalize current chunk
                chunk_text_str = "\n\n".join(current_chunk_parts)
                chunks.append(chunk_text_str)
                logger.debug(f"Chunk {len(chunks)}: {current_tokens} tokens")

                # Build overlap from end of current chunk
                overlap_buffer, overlap_tokens_count = _build_overlap_buffer(
                    current_chunk_parts, overlap_tokens, tokenizer
                )
                current_chunk_parts = overlap_buffer.copy()
                current_tokens = overlap_tokens_count

            current_chunk_parts.append(para)
            current_tokens += para_tokens

    # Add remaining text as final chunk
    if current_chunk_parts:
        chunks.append("\n\n".join(current_chunk_parts))

    logger.info(f"Created {len(chunks)} chunks from {total_tokens} tokens")
    return chunks


from typing import Tuple

def _build_overlap_buffer(
    parts: List[str], overlap_tokens: int, tokenizer
) -> Tuple[List[str], int]:
    """
    Take the last N tokens' worth of content from `parts` for overlap.
    Returns a tuple containing:
      - A list of parts that together fit within `overlap_tokens`
      - The total token count of those parts
    """
    buffer = []
    token_count = 0

    for part in reversed(parts):
        pt = count_tokens(part, tokenizer)
        if token_count + pt > overlap_tokens:
            break
        buffer.insert(0, part)
        token_count += pt

    return buffer, token_count


def estimate_chunks(text: str, chunk_tokens: int = DEFAULT_CHUNK_TOKENS) -> int:
    """
    Quick estimate of how many chunks will be generated,
    without actually splitting. Useful for progress displays.
    """
    tokenizer = get_tokenizer()
    total = count_tokens(text, tokenizer)
    if total <= chunk_tokens:
        return 1
    return max(1, round(total / (chunk_tokens * 0.85)))
