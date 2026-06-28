
## 2024-06-28 - Missing HTML Escaping in Streamlit UI (XSS)
**Vulnerability:** User and AI-generated outputs, such as arrays (bullet lists, insights, keywords, actions) and chat messages, were injected directly into Streamlit's `st.markdown(..., unsafe_allow_html=True)` without HTML sanitization. Also JS template literals in `_copy_button` were missing escaping for `$`.
**Learning:** The application heavily relies on Streamlit's `unsafe_allow_html=True` to build UI elements for displaying complex data. While custom CSS/HTML is used for the modern dark UI, variables concatenated inside the HTML structure can be execution vectors if a bad actor passes scripts into the PDF or chat.
**Prevention:** Always wrap any external data input injected into `unsafe_allow_html` templates with `html.escape()`. In JS templates written within Python f-strings, also escape `$` to mitigate template literal execution.
