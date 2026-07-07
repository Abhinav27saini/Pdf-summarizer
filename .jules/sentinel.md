## 2024-07-07 - Streamlit HTML Injection and JS Template Injection

**Vulnerability:** XSS via `unsafe_allow_html=True` in Streamlit and JavaScript Template Literal Injection in `_copy_button`.
**Learning:** Streamlit's `unsafe_allow_html=True` feature completely bypasses default sanitization, meaning that injecting unsanitized data directly into HTML templates creates a massive XSS vulnerability. Also, when using JavaScript string injection (e.g., `` `${var}` ``), escaping must follow a specific order (backslashes first) and must escape all JS string metacharacters like `` \ ` $ ``.
**Prevention:** Use `html.escape()` for all dynamically interpolated data when utilizing `st.markdown(..., unsafe_allow_html=True)`. Additionally, ensure correct replacement ordering (`\\` -> `\`, `` ` `` -> `` \` ``, `$` -> `\$`) when writing literal JS strings in Python.
