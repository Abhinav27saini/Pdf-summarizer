## 2024-05-18 - API Key Configuration Security
**Vulnerability:** CORS allow_origins=["*"] in production code bypasses ALLOWED_ORIGINS intended restriction.
**Learning:** Hardcoded wildcards in CORS bypass environment-based restrictions, exposing APIs globally.
**Prevention:** Always use environment variables for CORS origins, falling back to localhost or a restricted default.

## 2024-05-18 - XSS Risk in Streamlit Components
**Vulnerability:** User input and API responses injected into st.markdown(..., unsafe_allow_html=True) without html.escape().
**Learning:** Streamlit UI relies on manual HTML string formatting; escaping user inputs is required to prevent XSS.
**Prevention:** Use html.escape() before inserting variables into HTML template strings.

## 2024-05-18 - JS Injection in Client Copy Script
**Vulnerability:** In `_copy_button`, text is injected into JS template literals via `replace("\`", "\\\`").replace("\\", "\\\\")`, but misses escaping `$` which could result in JS evaluation like `${...}`.
**Learning:** JS template literals evaluate `${}` natively.
**Prevention:** Escape `$` characters in template literal injection.
