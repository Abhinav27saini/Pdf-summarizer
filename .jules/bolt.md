## 2024-07-14 - Character Counting Performance with Regex

**Learning:** Python generator expressions and loops are significantly slower than pre-compiled C-level `re.findall` for character counting operations. When checking string characters against ranges, avoiding python-level iteration yields a 2x speedup. Furthermore, standard strings (not raw strings `r""`) must be used for regex patterns with `\u` escapes since `r"\u4e00"` is interpreted literally. The regex `[a-zA-Z\u00AA\u00B5\u00BA\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u00FF]` correctly maps to `c.isalpha() and ord(c) < 256`.

**Action:** Whenever looping character-by-character to count matches against certain ranges or conditions, prefer pre-compiled `re.compile()` and `len(re.findall(string))` for maximum performance, ensuring standard strings are used for unicode escapes.
