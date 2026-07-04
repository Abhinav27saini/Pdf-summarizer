## 2024-07-04 - XSS in Streamlit Markdown UI
**Vulnerability:** XSS and JS Injection through unsanitized user/AI input in custom HTML Streamlit components using `st.markdown(..., unsafe_allow_html=True)`.
**Learning:** The application heavily relies on raw HTML formatting for modern UI elements. String formatting variables (like filename, summary, and chat messages) directly into these HTML strings allowed execution of malicious scripts if injected.
**Prevention:** Always use `html.escape()` for user or AI-generated inputs rendered in `st.markdown(..., unsafe_allow_html=True)` components. Also, ensure JavaScript template literals correctly escape backslashes, backticks, and dollar signs to prevent JS injection.
