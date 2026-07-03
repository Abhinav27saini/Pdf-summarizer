## 2024-05-24 - CORS Vulnerability
**Vulnerability:** Overly permissive CORS in main.py allows any origin (*)
**Learning:** The FastAPI backend uses `allow_origins=['*']` in `main.py`, which is a security gap that should be restricted in production.
**Prevention:** Restrict CORS origins in production.
