## 2024-10-26 - Cross-Site Scripting (XSS) in Streamlit Custom HTML

**Vulnerability:** The `_copy_button` function in `app.py` manually escaped backticks and backslashes in user-controlled summary text before injecting it into a JavaScript template literal within a `<script>` tag rendered via `st.markdown(..., unsafe_allow_html=True)`. This allowed an attacker to break out of the template literal (e.g., using `${...}`) or close the script tag (e.g., using `</script>`) to execute arbitrary JavaScript (XSS).
**Learning:** Manual string replacement is insufficient for securing variables injected into client-side JavaScript, especially when dealing with AI-generated text or user input.
**Prevention:** Use `json.dumps(text).replace('<', '\u003c')` to properly serialize strings into JSON before injecting them into JavaScript contexts within Streamlit custom HTML components.
