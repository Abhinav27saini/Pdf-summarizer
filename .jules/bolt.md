## 2024-05-18 - Optimized character counting in detect_language_hint
**Learning:** For text processing and character counting, utilizing pre-compiled regular expressions (`re.compile` with `re.findall`) performs significantly faster (~2x) than multi-pass Python-level generator expressions.
**Action:** Always prefer `re.findall` with pre-compiled patterns over generator comprehensions when counting characters within large strings or doing heuristic language checks in this codebase.
