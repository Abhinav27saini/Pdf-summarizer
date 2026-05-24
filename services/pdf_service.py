"""
services/pdf_service.py
------------------------
PDF text extraction with a multi-layer fallback chain:
  1. PyPDF2  (fast, basic)
  2. pdfplumber  (better formatting, tables)
  3. pytesseract OCR  (for scanned/image-based PDFs)

All methods return a list of per-page strings plus metadata.
"""

import os
import io
import logging
from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ExtractionResult:
    """Container for PDF extraction output."""
    pages: List[str] = field(default_factory=list)         # Per-page text
    full_text: str = ""                                      # Joined text
    page_count: int = 0
    method_used: str = ""                                    # e.g. 'pypdf2', 'pdfplumber', 'ocr'
    warnings: List[str] = field(default_factory=list)
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


def extract_with_pypdf2(pdf_path: str) -> ExtractionResult:
    """
    Primary extraction using PyPDF2.
    Fast but may lose some formatting.
    """
    result = ExtractionResult(method_used="pypdf2")
    try:
        import PyPDF2

        with open(pdf_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            result.page_count = len(reader.pages)

            # Extract metadata
            meta = reader.metadata or {}
            result.metadata = {
                "title": str(meta.get("/Title", "")),
                "author": str(meta.get("/Author", "")),
                "subject": str(meta.get("/Subject", "")),
                "creator": str(meta.get("/Creator", "")),
            }

            pages = []
            for i, page in enumerate(reader.pages):
                try:
                    text = page.extract_text() or ""
                    pages.append(text)
                except Exception as e:
                    logger.warning(f"PyPDF2: Failed to extract page {i}: {e}")
                    pages.append("")
                    result.warnings.append(f"Page {i+1} extraction failed: {str(e)[:100]}")

        result.pages = pages
        result.full_text = "\n\n".join(p for p in pages if p.strip())
        return result

    except ImportError:
        result.error = "PyPDF2 is not installed."
        return result
    except Exception as e:
        result.error = str(e)
        logger.error(f"PyPDF2 extraction failed: {e}")
        return result


def extract_with_pdfplumber(pdf_path: str) -> ExtractionResult:
    """
    Fallback extraction using pdfplumber.
    Better at preserving tables and complex layouts.
    """
    result = ExtractionResult(method_used="pdfplumber")
    try:
        import pdfplumber

        with pdfplumber.open(pdf_path) as pdf:
            result.page_count = len(pdf.pages)
            pages = []

            for i, page in enumerate(pdf.pages):
                try:
                    # Extract text, preserving layout
                    text = page.extract_text(layout=True) or ""
                    if not text.strip():
                        # Fallback: try without layout
                        text = page.extract_text() or ""
                    pages.append(text)
                except Exception as e:
                    logger.warning(f"pdfplumber: Failed page {i}: {e}")
                    pages.append("")
                    result.warnings.append(f"Page {i+1}: {str(e)[:100]}")

        result.pages = pages
        result.full_text = "\n\n".join(p for p in pages if p.strip())
        return result

    except ImportError:
        result.error = "pdfplumber is not installed."
        return result
    except Exception as e:
        result.error = str(e)
        logger.error(f"pdfplumber extraction failed: {e}")
        return result


def extract_with_ocr(pdf_path: str) -> ExtractionResult:
    """
    OCR-based extraction for scanned / image-only PDFs.
    Requires: pytesseract, pdf2image, Poppler.
    """
    result = ExtractionResult(method_used="ocr")
    try:
        import pytesseract
        from pdf2image import convert_from_path
        from PIL import Image

        logger.info("Starting OCR extraction (this may take a while)...")
        images = convert_from_path(pdf_path, dpi=200)
        result.page_count = len(images)
        pages = []

        for i, img in enumerate(images):
            try:
                text = pytesseract.image_to_string(img, lang="eng")
                pages.append(text)
                logger.debug(f"OCR page {i+1}: {len(text)} chars extracted")
            except Exception as e:
                logger.warning(f"OCR failed on page {i+1}: {e}")
                pages.append("")
                result.warnings.append(f"OCR page {i+1}: {str(e)[:100]}")

        result.pages = pages
        result.full_text = "\n\n".join(p for p in pages if p.strip())
        return result

    except ImportError as e:
        result.error = f"OCR dependencies not available: {e}"
        result.warnings.append("Install pytesseract, pdf2image, and Poppler for OCR support.")
        return result
    except Exception as e:
        result.error = str(e)
        logger.error(f"OCR extraction failed: {e}")
        return result


def extract_pdf_text(pdf_path: str, ocr_fallback: bool = True) -> ExtractionResult:
    """
    Master extraction orchestrator with fallback chain:
      1. Try PyPDF2
      2. If text is empty/poor, try pdfplumber
      3. If still empty and OCR enabled, try pytesseract

    Returns ExtractionResult with the best available output.
    """
    if not os.path.exists(pdf_path):
        return ExtractionResult(error=f"File not found: {pdf_path}")

    # --- Attempt 1: PyPDF2 ---
    result = extract_with_pypdf2(pdf_path)

    text_length = len(result.full_text.strip())
    logger.info(f"PyPDF2 extracted {text_length} characters from {result.page_count} pages")

    # If PyPDF2 got reasonable text, use it
    if not result.error and text_length > 100:
        return result

    # --- Attempt 2: pdfplumber ---
    logger.info("Falling back to pdfplumber...")
    plumber_result = extract_with_pdfplumber(pdf_path)
    plumber_length = len(plumber_result.full_text.strip())

    if not plumber_result.error and plumber_length > 100:
        logger.info(f"pdfplumber extracted {plumber_length} characters")
        if plumber_length > text_length:
            # Merge metadata from pypdf2 if available
            if result.metadata:
                plumber_result.metadata = result.metadata
            return plumber_result

    # Use whichever got more text so far
    if plumber_length > text_length:
        result = plumber_result
        text_length = plumber_length

    # --- Attempt 3: OCR ---
    if ocr_fallback and text_length < 50:
        logger.info("Text extraction yielded little content. Attempting OCR...")
        ocr_result = extract_with_ocr(pdf_path)

        if not ocr_result.error and len(ocr_result.full_text.strip()) > 50:
            logger.info("OCR extraction successful.")
            ocr_result.metadata = result.metadata  # preserve metadata
            return ocr_result
        else:
            # OCR also failed — attach warning to best result
            result.warnings.append(
                "OCR attempted but yielded little text. "
                "The PDF may be scanned with poor quality or contain only images."
            )
            if ocr_result.error:
                result.warnings.append(f"OCR error: {ocr_result.error}")

    # If we got nothing at all
    if not result.full_text.strip():
        result.error = (
            "Could not extract any text from this PDF. "
            "It may be encrypted, password-protected, or contain only images without OCR support."
        )

    return result
