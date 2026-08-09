## 2024-05-24 - Prevent XSS in Streamlit Custom Components
**Vulnerability:** Client-side JavaScript execution payloads within custom HTML components (like copy buttons) were vulnerable to XSS and breakage because they relied on manual string replacements (e.g., `replace('`', '\\`')`) to inject Python strings.
**Learning:** Manual string escaping often misses edge cases like '$', backticks, and backslashes, making the application susceptible to JS injection if the user input is malicious.
**Prevention:** When injecting Python string variables into client-side JavaScript within custom HTML components, always use `json.dumps(text).replace('<', '\u003c')` to securely serialize the data and prevent HTML script tag breakage or JS injection.
