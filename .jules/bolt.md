## 2023-10-24 - Pre-compiled Regex Outperforms Generators for Bounded String Counts
**Learning:** For counting specific Unicode character subsets on moderate-length strings (e.g., first 2000 chars of a PDF), pre-compiled regexes with `len(re.findall())` run roughly 2x faster than using `sum(1 for c in string if ...)` because they eliminate Python-level iteration overhead.
**Action:** When implementing text sanitization or language detection rules, prioritize `re.compile()` combined with C-level sequence methods over manual Python list comprehensions or generators.
