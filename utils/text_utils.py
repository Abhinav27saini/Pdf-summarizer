"""
utils/text_utils.py
-------------------
Text sanitization, cleaning, and language detection utilities.
"""

import re
import unicodedata
from typing import Optional
import logging

logger = logging.getLogger(__name__)


# Pre-compile regular expressions for faster text sanitization
_CONTROL_CHAR_RE = re.compile(r"[\x01-\x08\x0b\x0c\x0e-\x1f\x7f]")
_MULTIPLE_NEWLINES_RE = re.compile(r"\n{3,}")
_MULTIPLE_SPACES_RE = re.compile(r"[ \t]{2,}")

def sanitize_text(text: str) -> str:
    """
    Clean and sanitize extracted text:
    - Remove null bytes and control characters
    - Normalize unicode
    - Fix common encoding artifacts
    - Collapse excessive whitespace
    """
    if not text:
        return ""

    # Remove null bytes
    text = text.replace("\x00", "")

    # Normalize unicode (NFC form)
    text = unicodedata.normalize("NFC", text)

    # Remove non-printable control characters (except newlines and tabs)
    text = _CONTROL_CHAR_RE.sub("", text)

    # Fix common PDF encoding artifacts: ligatures, special dashes, quotes
    replacements = {
        "\ufb01": "fi",   # fi ligature
        "\ufb02": "fl",   # fl ligature
        "\u2013": "-",    # en dash
        "\u2014": "--",   # em dash
        "\u2018": "'",    # left single quote
        "\u2019": "'",    # right single quote
        "\u201c": '"',    # left double quote
        "\u201d": '"',    # right double quote
        "\u2026": "...",  # ellipsis
        "\u00a0": " ",    # non-breaking space
    }
    for bad, good in replacements.items():
        if bad in text:
            text = text.replace(bad, good)

    # Collapse more than 3 consecutive newlines to 2
    text = _MULTIPLE_NEWLINES_RE.sub("\n\n", text)

    # Collapse multiple spaces (but preserve newlines)
    text = _MULTIPLE_SPACES_RE.sub(" ", text)

    # Strip trailing whitespace on each line
    lines = [line.rstrip() for line in text.splitlines()]
    text = "\n".join(lines)

    return text.strip()


def truncate_text(text: str, max_chars: int = 100_000) -> str:
    """
    Truncate text to a maximum character length.
    Tries to cut at a paragraph boundary.
    """
    if len(text) <= max_chars:
        return text

    truncated = text[:max_chars]
    # Try to cut at last paragraph boundary
    last_para = truncated.rfind("\n\n")
    if last_para > max_chars * 0.8:
        truncated = truncated[:last_para]

    return truncated + "\n\n[... Document truncated for processing ...]"


def word_count(text: str) -> int:
    """Return approximate word count."""
    return len(text.split())


def detect_language_hint(text: str) -> str:
    """
    Simple heuristic language detection based on character sets.
    Returns a language hint string like 'English', 'Chinese', etc.
    Falls back to 'English' if uncertain.
    """
    if not text or len(text) < 50:
        return "English"

    sample = text[:2000]

    # Count character ranges in a single pass to avoid multiple loop overheads
    cjk_count = 0
    arabic_count = 0
    cyrillic_count = 0
    devanagari_count = 0

    for c in sample:
        if "\u4e00" <= c <= "\u9fff":
            cjk_count += 1
        elif "\u0600" <= c <= "\u06ff":
            arabic_count += 1
        elif "\u0400" <= c <= "\u04ff":
            cyrillic_count += 1
        elif "\u0900" <= c <= "\u097f":
            devanagari_count += 1

    total = max(len(sample), 1)

    if cjk_count / total > 0.1:
        return "Chinese/Japanese/Korean"
    elif arabic_count / total > 0.1:
        return "Arabic"
    elif cyrillic_count / total > 0.1:
        return "Russian/Cyrillic"
    elif devanagari_count / total > 0.1:
        return "Hindi/Devanagari"
    else:
        return "English"


def extract_page_range_text(pages_text: list, start: int = 0, end: Optional[int] = None) -> str:
    """Extract and join text from a range of pages."""
    if end is None:
        end = len(pages_text)
    selected = pages_text[start:end]
    return "\n\n".join(page for page in selected if page.strip())
