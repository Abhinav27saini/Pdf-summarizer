"""
api/routes.py
--------------
FastAPI route definitions for the PDF Summarizer API.

Endpoints:
  GET  /health         — liveness check
  POST /summarize      — upload PDF, receive structured JSON summary
  POST /chat           — chat with PDF content (bonus feature)
"""

import os
import asyncio
import logging
from typing import Optional, List, Dict, Any

from fastapi import APIRouter, File, UploadFile, HTTPException, Form, Depends, Header
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from services.pdf_service import extract_pdf_text
from services.summarization_service import summarize_text, chat_with_pdf
from services.cache_service import summary_cache
from utils.file_utils import validate_pdf_file, compute_file_hash, save_temp_file, delete_temp_file
from utils.text_utils import sanitize_text

logger = logging.getLogger(__name__)
router = APIRouter()


# ---------------------------------------------------------------------------
# Response models
# ---------------------------------------------------------------------------

class HealthResponse(BaseModel):
    status: str
    message: str
    api_key_configured: bool
    version: str = "1.0.0"


class SummaryResponse(BaseModel):
    success: bool
    filename: str
    file_hash: str
    cached: bool
    page_count: int
    word_count: int
    chunk_count: int
    language: str
    model_used: str
    processing_time_sec: float
    concise_summary: str
    detailed_summary: str
    bullet_points: List[str]
    key_insights: List[str]
    keywords: List[str]
    action_items: List[str]
    warnings: List[str]


class ChatRequest(BaseModel):
    question: str
    context: str
    conversation_history: Optional[List[Dict[str, str]]] = None
    model: str = "gpt-3.5-turbo"


class ChatResponse(BaseModel):
    answer: str
    success: bool


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@router.get("/health", response_model=HealthResponse, tags=["Status"])
async def health_check():
    """
    Liveness check endpoint.
    Returns API status and whether the OpenAI API key is configured.
    """
    api_key = os.getenv("OPENAI_API_KEY", "")
    return HealthResponse(
        status="ok",
        message="PDF Summarizer API is running.",
        api_key_configured=bool(api_key and len(api_key) > 10),
    )


# ---------------------------------------------------------------------------
# PDF Summarization
# ---------------------------------------------------------------------------

@router.post("/summarize", response_model=SummaryResponse, tags=["Summarization"])
async def summarize_pdf(
    file: UploadFile = File(..., description="PDF file to summarize"),
    length: str = Form(default="medium", description="Summary length: 'short', 'medium', or 'long'"),
    language: str = Form(default="auto", description="Output language (e.g. 'English', 'Spanish', or 'auto')"),
    model: str = Form(default="gpt-3.5-turbo", description="OpenAI model name"),
    use_ocr: bool = Form(default=True, description="Enable OCR fallback for scanned PDFs"),
    authorization: Optional[str] = Header(None, description="Bearer token (OpenAI API Key)"),
):
    """
    Upload a PDF file and receive a comprehensive AI-generated summary.

    - Accepts only PDF files up to 20 MB
    - Extracts text using PyPDF2 + pdfplumber + optional OCR
    - Chunks text and summarizes via OpenAI
    - Returns structured JSON with multiple summary formats
    - Results are cached by file hash to avoid duplicate API calls
    """
    # Validate parameters
    if length not in ("short", "medium", "long"):
        raise HTTPException(status_code=400, detail="'length' must be 'short', 'medium', or 'long'.")

    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided.")

    # Read file bytes
    try:
        file_bytes = await file.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not read uploaded file: {e}")

    # Validate file
    is_valid, error_msg = validate_pdf_file(file_bytes, file.filename)
    if not is_valid:
        raise HTTPException(status_code=422, detail=error_msg)

    # Check cache
    file_hash = compute_file_hash(file_bytes)
    cache_key = f"{file_hash}:{length}:{language}:{model}"
    cached_result = summary_cache.get(cache_key)

    if cached_result:
        logger.info(f"Cache HIT for {file.filename} ({file_hash[:8]}...)")
        return JSONResponse(content={**cached_result, "cached": True})

    # Save to temp file
    temp_path = None
    try:
        temp_path = save_temp_file(file_bytes)

        # Extract PDF text
        logger.info(f"Extracting text from: {file.filename}")
        extraction = extract_pdf_text(temp_path, ocr_fallback=use_ocr)

        if extraction.error and not extraction.full_text.strip():
            raise HTTPException(
                status_code=422,
                detail=f"Text extraction failed: {extraction.error}",
            )

        # Sanitize
        clean_text = sanitize_text(extraction.full_text)

        if not clean_text.strip():
            raise HTTPException(
                status_code=422,
                detail=(
                    "No readable text found in this PDF. "
                    "The file may be scanned, encrypted, or contain only images."
                ),
            )

        # Summarize
        logger.info(f"Summarizing '{file.filename}' — {len(clean_text)} chars, {extraction.page_count} pages")
        api_key = authorization.replace("Bearer ", "") if authorization and authorization.startswith("Bearer ") else None

        summary = await summarize_text(
            text=clean_text,
            page_count=extraction.page_count,
            length=length,
            language=language,
            model=model,
            api_key=api_key,
        )

        # Merge extraction warnings
        all_warnings = extraction.warnings + summary.warnings

        response_data = {
            "success": True,
            "filename": file.filename,
            "file_hash": file_hash,
            "cached": False,
            "page_count": extraction.page_count,
            "word_count": summary.word_count,
            "chunk_count": summary.chunk_count,
            "language": summary.language,
            "model_used": summary.model_used,
            "processing_time_sec": summary.processing_time_sec,
            "concise_summary": summary.concise_summary,
            "detailed_summary": summary.detailed_summary,
            "bullet_points": summary.bullet_points,
            "key_insights": summary.key_insights,
            "keywords": summary.keywords,
            "action_items": summary.action_items,
            "warnings": all_warnings,
        }

        # Store in cache
        summary_cache.set(cache_key, response_data)

        return JSONResponse(content=response_data)

    except HTTPException:
        raise
    except RuntimeError as e:
        # Known pipeline errors (API key issues, rate limits, etc.)
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.exception(f"Unexpected error during summarization: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
    finally:
        # Always clean up temp file
        if temp_path:
            delete_temp_file(temp_path)


# ---------------------------------------------------------------------------
# Chat with PDF
# ---------------------------------------------------------------------------

@router.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat_pdf(request: ChatRequest, authorization: Optional[str] = Header(None)):
    """
    Ask a question about a previously processed PDF document.

    Provide the extracted document text as `context` along with your `question`.
    Optional `conversation_history` enables multi-turn dialogue.
    """
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    if not request.context.strip():
        raise HTTPException(status_code=400, detail="Document context cannot be empty.")

    try:
        api_key = authorization.replace("Bearer ", "") if authorization and authorization.startswith("Bearer ") else None

        answer = await chat_with_pdf(
            question=request.question,
            context=request.context,
            conversation_history=request.conversation_history,
            model=request.model,
            api_key=api_key,
        )
        return ChatResponse(answer=answer, success=True)
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.exception(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")
