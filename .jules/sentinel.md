## 2026-08-17 - [Fix XSS in PDF upload filename display]
**Vulnerability:** User-controlled input (`uploaded_file.name`) was injected directly into an HTML string passed to Streamlit's `st.markdown(..., unsafe_allow_html=True)` without any sanitization.
**Learning:** Streamlit apps that render dynamic HTML elements (e.g. via `unsafe_allow_html=True`) are susceptible to XSS if user input is not escaped.
**Prevention:** Always sanitize user input using `html.escape()` or similar before injecting it into HTML contexts.
