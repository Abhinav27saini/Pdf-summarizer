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
    text = re.sub(r"[\x01-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)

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
        text = text.replace(bad, good)

    # Collapse more than 3 consecutive newlines to 2
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Collapse multiple spaces (but preserve newlines)
    text = re.sub(r"[ \t]{2,}", " ", text)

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


# Pre-compiled regular expressions for faster character range detection
# Using standard strings for correct unicode range compilation
_CJK_RE = re.compile("[\u4e00-\u9fff]")
# Exclude non-alphabetic chars from Latin-1 Supplement: \u00D7 (×) and \u00F7 (÷)
# Include alphabetic chars < 256 missed before, e.g. \u00AA (ª), \u00B5 (µ), \u00BA (º)
_LATIN_RE = re.compile("[a-zA-Z\u00AA\u00B5\u00BA\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u00FF]")
_ARABIC_RE = re.compile("[\u0600-\u06ff]")
_CYRILLIC_RE = re.compile("[\u0400-\u04ff]")
_DEVANAGARI_RE = re.compile("[\u0900-\u097f]")

def detect_language_hint(text: str) -> str:
    """
    Simple heuristic language detection based on character sets.
    Returns a language hint string like 'English', 'Chinese', etc.
    Falls back to 'English' if uncertain.
    """
    if not text or len(text) < 50:
        return "English"

    sample = text[:2000]

    # Count character ranges
    # ⚡ Optimization: Pre-compiled regexes with sum(1 for _ in re.finditer()) are faster
    # and more memory efficient than Python-level multi-pass generator expressions.
    cjk_count = sum(1 for _ in _CJK_RE.finditer(sample))
    latin_count = sum(1 for _ in _LATIN_RE.finditer(sample))
    arabic_count = sum(1 for _ in _ARABIC_RE.finditer(sample))
    cyrillic_count = sum(1 for _ in _CYRILLIC_RE.finditer(sample))
    devanagari_count = sum(1 for _ in _DEVANAGARI_RE.finditer(sample))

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
