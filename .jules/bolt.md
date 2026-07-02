## 2024-07-02 - Optimize language detection via regex
**Learning:** For text processing and character counting optimizations in this Python codebase, utilizing pre-compiled regular expressions (`re.compile` with `re.findall`) performs significantly faster (~4x speedup) than multi-pass Python-level generator expressions (`sum(1 for c in sample if ...)`), even though it allocates lists of matches.
**Action:** Always favor pre-compiled regex for character counting or pattern scanning across large strings instead of iterating characters in pure Python loops.
