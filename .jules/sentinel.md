## 2024-05-18 - Overly Permissive CORS Configuration
**Vulnerability:** The FastAPI backend in `main.py` configured CORS with `allow_origins=["*"]`, permitting any origin to make cross-origin requests to the API.
**Learning:** This widespread configuration is highly risky as it completely bypasses Same-Origin Policy (SOP) protections, making the API vulnerable to Cross-Site Request Forgery (CSRF) and exposing sensitive data to unauthorized third-party sites.
**Prevention:** Always restrict `allow_origins` to explicitly trusted domains using environment variables (e.g., `ALLOWED_ORIGINS`). For local development, fallback to specific local ports (e.g., `http://localhost:8501`, `http://localhost:3000`) rather than using a wildcard.
