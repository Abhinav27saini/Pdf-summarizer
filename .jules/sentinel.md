## 2024-08-18 - XSS in Streamlit Markdown
**Vulnerability:** User-uploaded filenames (`uploaded_file.name`) were being directly interpolated into an f-string and rendered using `st.markdown(..., unsafe_allow_html=True)`, creating a high-severity Cross-Site Scripting (XSS) vulnerability.
**Learning:** `unsafe_allow_html=True` acts as a dangerous sink in Streamlit applications. When combined with unsanitized user input (like filenames, which are often overlooked as attack vectors), it allows for arbitrary script injection.
**Prevention:** Always use `html.escape()` or an equivalent sanitization function on any user-controlled data before rendering it in Streamlit contexts where `unsafe_allow_html=True` is enabled. Treat filenames and other metadata as untrusted input.
