## 2024-05-24 - Streamlit `st.markdown` XSS Vulnerabilities
**Vulnerability:** XSS (Cross-Site Scripting) vulnerabilities when using `st.markdown(..., unsafe_allow_html=True)` without proper sanitization. Specifically, AI-generated text or user inputs (like file names) were injected directly into HTML cards and chat bubbles.
**Learning:** Streamlit's `unsafe_allow_html=True` allows direct HTML injection. Any variables interpolated into these HTML strings must be explicitly escaped, as Streamlit's default safety mechanisms are bypassed.
**Prevention:** Always use `html.escape()` on any dynamic content (user inputs, AI-generated data, filenames) before inserting it into f-strings that will be rendered with `unsafe_allow_html=True`.
