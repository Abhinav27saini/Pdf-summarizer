## 2025-03-01 - XSS in Streamlit Custom HTML
**Vulnerability:** XSS vulnerability in st.markdown(..., unsafe_allow_html=True) and JS injection in custom HTML buttons due to unescaped user and AI-generated input.
**Learning:** Streamlit native components are safe, but unsafe_allow_html=True embeds raw HTML strings into the DOM. String formatting without html.escape() or proper serialization like json.dumps() in JavaScript template literals exposes the app to script injection.
**Prevention:** Always use html.escape() on dynamic text embedded in HTML strings, and use json.dumps().replace('<', '\u003c') when passing Python strings into JavaScript template literals.
