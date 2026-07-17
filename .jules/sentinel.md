## 2024-05-24 - Cross-Site Scripting (XSS) in Streamlit Frontend

**Vulnerability:**
The Streamlit frontend app used `st.markdown(..., unsafe_allow_html=True)` extensively without sanitizing variables containing user and AI-generated outputs. This led to a high-severity Cross-Site Scripting (XSS) vulnerability. Additionally, an insecure JS payload injection pattern using manual escaping within template literals was present in the custom copy button functionality.

**Learning:**
Streamlit components rendered via `unsafe_allow_html=True` do not offer out-of-the-box HTML sanitization. Also, standard f-strings and basic string replacement methods like `.replace()` miss crucial escaping cases (e.g., `$` for JS evaluation, backslashes, line breaks) that could result in JS evaluation or injection inside an injected script tag block. The standard Python `html` module must be carefully aliased or scoped to prevent shadowing local variables named `html`.

**Prevention:**
Always invoke `html.escape()` on text inputs when constructing strings bound for `unsafe_allow_html=True`. When passing strings into embedded JavaScript (like inline event handlers or script tags), use securely serialized `json.dumps(data).replace('<', '\u003c')` rather than backticks or f-strings to pass variables reliably and safely without breaking script tags.
