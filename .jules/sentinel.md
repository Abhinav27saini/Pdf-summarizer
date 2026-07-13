## 2025-05-18 - XSS in JS injection via Python f-strings
**Vulnerability:** XSS/JS Injection in Streamlit frontend component. Python strings were manually escaped with `.replace("`", "\\`")` and interpolated via f-strings directly into `<script>` payloads.
**Learning:** Manual escaping of special characters like backticks and backslashes is incomplete and allows XSS or unintended logic execution if arbitrary JS code or template literal variables like `${}` are passed. Streamlit custom HTML components (`unsafe_allow_html=True`) are common injection vectors.
**Prevention:** When injecting Python string variables into client-side JavaScript execution payloads, use `json.dumps()` instead of f-strings and manual replacements to properly escape text and prevent JS injection.
