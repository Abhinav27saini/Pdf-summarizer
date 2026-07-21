## 2025-02-14 - Overly Permissive CORS Configuration
**Vulnerability:** The FastAPI backend used a wildcard `["*"]` for CORS `allow_origins`, allowing any website to make cross-origin requests to the API. This could potentially expose sensitive data or allow unauthorized actions if a user's browser executes malicious scripts from another origin while authenticated or holding valid session state for the API.
**Learning:** Hardcoded wildcard CORS is a common anti-pattern during development that often leaks into production if not parameterized.
**Prevention:** Always configure `allow_origins` using environment variables (e.g., `ALLOWED_ORIGINS`), parsing it as a list and defaulting to an empty list `[]` to enforce strict explicit allowlisting.
