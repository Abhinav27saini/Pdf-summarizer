## 2024-05-16 - Prevent Unauthorized Cross-Origin Requests
**Vulnerability:** The FastAPI backend configured CORS with a wildcard `["*"]` for `allow_origins`. This permitted any website to make cross-origin requests to the API on behalf of a user.
**Learning:** Hardcoded wildcard CORS rules bypass crucial browser security boundaries and can allow arbitrary sites to read or write data if no secondary defenses are in place. Always strictly control allowed origins.
**Prevention:** The FastAPI backend in `main.py` configures CORS via the `ALLOWED_ORIGINS` environment variable to securely restrict access, avoiding overly permissive wildcard configurations.
