## 2024-05-24 - Cross-Site Scripting (XSS) in Streamlit Custom Components and Permissive CORS
**Vulnerability:** XSS vulnerability in `app.py` via `navigator.clipboard.writeText` injected JavaScript, and overly permissive CORS configuration (`allow_origins=["*"]`) in `main.py`.
**Learning:** Manual string replacements are insufficient to prevent injection when rendering custom HTML blocks containing JavaScript in Streamlit apps. Permissive CORS configurations can allow unauthorized cross-origin requests.
**Prevention:** Use `json.dumps()` for secure serialization of template variables injected into JavaScript components, and strictly define `ALLOWED_ORIGINS` dynamically through environment variables or safe defaults (e.g., local ports) for CORS middleware.
