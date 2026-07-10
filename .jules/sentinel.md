## 2026-07-10 - Sentinel: Restrict CORS Origins

**Vulnerability:** The FastAPI backend used a wildcard (`allow_origins=["*"]`) for CORS configuration, allowing any origin to make requests to the API.
**Learning:** This is a common shortcut for development but poses a high security risk in production by potentially allowing malicious sites to make cross-origin requests.
**Prevention:** Always restrict CORS origins. Use environment variables (like `ALLOWED_ORIGINS`) to configure acceptable origins, falling back to secure defaults for local development.