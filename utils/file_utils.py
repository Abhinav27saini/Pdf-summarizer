"""
utils/file_utils.py
-------------------
File validation, temp file management, and secure cleanup.
"""

import os
import hashlib
import tempfile
import shutil
from typing import Optional, Tuple
import logging

logger = logging.getLogger(__name__)

# Allowed MIME magic bytes for PDF validation
PDF_MAGIC_BYTES = b"%PDF"
MAX_FILE_SIZE_MB = 20
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


def validate_pdf_file(file_bytes: bytes, filename: str) -> Tuple[bool, str]:
    """
    Validate that the uploaded file is a legitimate PDF.
    Checks:
      - File extension
      - Magic bytes (content sniffing)
      - File size limit
    Returns (is_valid, error_message)
    """
    # Check extension
    if not filename.lower().endswith(".pdf"):
        return False, "Invalid file type. Only .pdf files are accepted."

    # Check file size
    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        size_mb = len(file_bytes) / (1024 * 1024)
        return False, f"File too large ({size_mb:.1f} MB). Maximum allowed size is {MAX_FILE_SIZE_MB} MB."

    # Check magic bytes
    if not file_bytes.startswith(PDF_MAGIC_BYTES):
        return False, "File content does not appear to be a valid PDF."

    # Check minimum size (a valid PDF should be at least a few hundred bytes)
    if len(file_bytes) < 100:
        return False, "File is too small to be a valid PDF."

    return True, ""


def compute_file_hash(file_bytes: bytes) -> str:
    """Compute MD5 hash of file content for caching purposes."""
    return hashlib.md5(file_bytes).hexdigest()


def save_temp_file(file_bytes: bytes, suffix: str = ".pdf") -> str:
    """
    Save bytes to a secure temporary file.
    Returns the absolute path to the temp file.
    Caller is responsible for deleting the file after use.
    """
    fd, temp_path = tempfile.mkstemp(suffix=suffix)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(file_bytes)
        logger.debug(f"Saved temp file: {temp_path}")
        return temp_path
    except Exception as e:
        # Clean up on failure
        try:
            os.close(fd)
        except Exception:
            pass
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise RuntimeError(f"Failed to save temporary file: {e}") from e


def delete_temp_file(path: str) -> None:
    """Safely delete a temporary file, suppressing errors."""
    try:
        if path and os.path.exists(path):
            os.remove(path)
            logger.debug(f"Deleted temp file: {path}")
    except Exception as e:
        logger.warning(f"Could not delete temp file {path}: {e}")


def get_file_size_str(size_bytes: int) -> str:
    """Return human-readable file size string."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
