## 2024-05-19 - String Counting Optimization
**Learning:** For text processing and character counting optimizations in Python, pre-compiled regular expressions (`re.compile` with `re.findall`) perform significantly faster (~2x) than multi-pass Python-level generator expressions like `sum(...)`.
**Action:** Always prefer pre-compiled regexes for bulk character classification or counting tasks to minimize Python interpreter overhead.
