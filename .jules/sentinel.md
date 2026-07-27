## 2024-05-15 - Overly permissive CORS in FastAPI backend
**Vulnerability:** The FastAPI backend in `main.py` was configured with `allow_origins=["*"]`, allowing any external website to make cross-origin requests to the API. This could lead to unauthorized access or CSRF-like attacks if the API is exposed or user sessions are involved.
**Learning:** The permissive default was likely used for easier local development with the Streamlit frontend.
**Prevention:** Always explicitly configure allowed origins. For local development, default to expected local ports (e.g., http://localhost:8501, http://localhost:3000) rather than `["*"]`, and use an environment variable (like `ALLOWED_ORIGINS`) to configure origins securely in production.
