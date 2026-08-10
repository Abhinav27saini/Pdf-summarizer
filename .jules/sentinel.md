## 2024-08-10 - [Fix XSS in Copy Button]
**Vulnerability:** XSS vulnerability in Streamlit `_copy_button` where Python strings were injected into JS without proper JSON serialization.
**Learning:** Manual string replacements (e.g. `.replace("\`", "\\\`")`) miss edge cases and allow XSS when injected via `unsafe_allow_html=True`.
**Prevention:** Always use `json.dumps(text).replace('<', '\u003c')` to securely serialize data and prevent HTML script tag breakage or JS injection.
