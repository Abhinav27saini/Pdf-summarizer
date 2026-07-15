## 2024-05-24 - Fast Character Counting with Regex
**Learning:** For text processing and character counting optimizations on bounded strings in Python, using `len(re.findall())` with pre-compiled regular expressions is significantly faster than generator expressions or manual iterations because it completely sidesteps the Python-level loop overhead.
**Action:** When counting occurrences of specific character classes or patterns in bounded text, prefer compiled regex `.findall()` over manual loops or generators.
