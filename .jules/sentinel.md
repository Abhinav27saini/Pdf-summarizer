## 2025-02-28 - JS Injection via Template Literals in Streamlit
**Vulnerability:** Client-side JavaScript execution payloads within custom HTML components (like copy-to-clipboard buttons) used manual string escaping (`.replace()`) and f-strings with template literals, leaving them vulnerable to XSS and JS injection (e.g., via `${...}` execution or `</script>` breakouts).
**Learning:** Manual string replacement is insufficient for sanitizing data injected into JavaScript. Template literals evaluate expressions, and simple backtick/backslash escapes miss many edge cases.
**Prevention:** Prefer using `json.dumps()` to properly and securely serialize strings for JS evaluation, and additionally replace `<` with `\u003c` to prevent script tag breakage.
