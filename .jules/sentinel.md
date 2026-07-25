## 2024-07-25 - Fix Permissive CORS Configuration
**Vulnerability:** The FastAPI backend used a highly permissive CORS configuration (`allow_origins=["*"]`) that allowed any external website to make cross-origin requests to the API.
**Learning:** This is a critical security vulnerability, especially if the API relies on cookies or handles sensitive user data, because it can enable cross-site attacks.
**Prevention:** Always restrict `allow_origins` to trusted domains. Utilize environment variables (e.g. `ALLOWED_ORIGINS`) for configuration and provide safe defaults (like `localhost` for development) when none are provided.
