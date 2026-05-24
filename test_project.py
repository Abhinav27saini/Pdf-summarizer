"""
test_project.py - Quick functional test for all modules
Run: python test_project.py
"""
import sys
sys.path.insert(0, '.')

def test_file_validation():
    from utils.file_utils import validate_pdf_file, compute_file_hash
    # Valid PDF
    fake_pdf = b'%PDF-1.4 test content here with enough bytes to pass size check ' * 5
    ok, msg = validate_pdf_file(fake_pdf, 'test.pdf')
    assert ok, f"Should be valid: {msg}"
    print("  [PASS] valid PDF accepted")

    # Bad extension
    ok, msg = validate_pdf_file(fake_pdf, 'test.docx')
    assert not ok
    print("  [PASS] bad extension rejected:", msg)

    # File hash
    h = compute_file_hash(fake_pdf)
    assert len(h) == 32
    print("  [PASS] file hash:", h)


def test_text_utils():
    from utils.text_utils import sanitize_text, detect_language_hint, truncate_text
    dirty = "Hello\x00 World\u2013nice\ufb01le\u00a0text\n\n\n\n\n  extra spaces  "
    clean = sanitize_text(dirty)
    assert "\x00" not in clean
    print("  [PASS] sanitize_text:", repr(clean))

    lang = detect_language_hint("This is an English sentence about machine learning.")
    print("  [PASS] language detected:", lang)

    long_text = "word " * 10000
    truncated = truncate_text(long_text, max_chars=500)
    assert len(truncated) <= 600
    print(f"  [PASS] truncate: {len(truncated)} chars")


def test_chunking():
    from services.chunking_service import chunk_text, estimate_chunks
    sentences = ["This is sentence number " + str(i) + "." for i in range(500)]
    text = " ".join(sentences)
    chunks = chunk_text(text, chunk_tokens=500)
    assert len(chunks) >= 1
    print(f"  [PASS] chunking: {len(chunks)} chunks from {len(text.split())} words")
    est = estimate_chunks(text, chunk_tokens=500)
    print(f"  [PASS] estimated chunks: {est}")


def test_cache():
    from services.cache_service import SummaryCache
    cache = SummaryCache(max_size=5, ttl_seconds=3600)
    cache.set("key1", {"result": "hello"})
    result = cache.get("key1")
    assert result == {"result": "hello"}
    print("  [PASS] cache SET/GET:", result)
    miss = cache.get("nonexistent")
    assert miss is None
    print("  [PASS] cache MISS: None")
    stats = cache.stats()
    assert stats["hits"] == 1
    print("  [PASS] cache stats:", stats)


def test_export():
    from utils.export_utils import export_as_txt_bytes
    sample = {
        "concise_summary": "This is a test summary.",
        "detailed_summary": "Longer detailed explanation for testing.",
        "bullet_points": ["Point 1", "Point 2"],
        "key_insights": ["Insight 1"],
        "keywords": ["test", "ai", "pdf"],
        "action_items": ["Action 1"],
        "word_count": 100,
        "page_count": 5,
        "language": "English",
    }
    txt = export_as_txt_bytes(sample, "test.pdf")
    assert len(txt) > 100
    print(f"  [PASS] TXT export: {len(txt)} bytes")
    assert b"AI-POWERED PDF SUMMARY REPORT" in txt
    print("  [PASS] TXT export contains expected header")


def test_json_parsing():
    from services.summarization_service import _parse_json_response
    valid_json = '{"concise_summary": "hello", "detailed_summary": "world", "bullet_points": ["a", "b"], "key_insights": [], "keywords": ["k1"], "action_items": []}'
    result = _parse_json_response(valid_json)
    assert result["concise_summary"] == "hello"
    print("  [PASS] JSON parsing: valid JSON")

    # JSON in markdown fences
    fenced = "```json\n" + valid_json + "\n```"
    result2 = _parse_json_response(fenced)
    assert result2["concise_summary"] == "hello"
    print("  [PASS] JSON parsing: markdown fences stripped")


if __name__ == "__main__":
    tests = [
        ("File Validation", test_file_validation),
        ("Text Utilities", test_text_utils),
        ("Chunking Service", test_chunking),
        ("Cache Service", test_cache),
        ("Export Utils", test_export),
        ("JSON Parsing", test_json_parsing),
    ]

    passed = 0
    failed = 0
    for name, fn in tests:
        print(f"\nTesting {name}...")
        try:
            fn()
            passed += 1
        except Exception as e:
            print(f"  [FAIL] {e}")
            import traceback
            traceback.print_exc()
            failed += 1

    print(f"\n{'='*40}")
    print(f"Results: {passed} passed, {failed} failed")
    if failed == 0:
        print("All tests passed!")
    sys.exit(failed)
