## 2025-02-28 - Optimize language detection character counting
**Learning:** For text processing and character counting optimizations on bounded strings in this Python codebase, using `len(re.findall())` with pre-compiled regular expressions is roughly 2x faster than using generator expressions with `sum(1 for ...)`.
**Action:** When performing character set counting or similar string traversal in Python, pre-compile `re` objects and use `len(re.findall())` instead of iteration loops if performance is critical.
