## 2024-07-08 - XSS in Streamlit unsafe_allow_html
**Vulnerability:** XSS vulnerabilities through unsanitized user and AI inputs rendered using `st.markdown(..., unsafe_allow_html=True)` and JS injection in custom component template literals.
**Learning:** Streamlit's `unsafe_allow_html=True` feature requires rigorous explicit sanitization using `html.escape()` for any dynamic text, and JS injections require properly escaping backslashes, backticks, and dollar signs to prevent breaking template literals. In Python, avoid shadowing the `html` library by renaming variables.
**Prevention:** Always sanitize inputs directly injected into HTML snippets using `html.escape()` and thoroughly escape JS strings in Streamlit custom components.
