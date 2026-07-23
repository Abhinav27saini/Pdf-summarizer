## 2024-05-23 - Restrict Overly Permissive CORS

**Vulnerability:** The FastAPI backend had `allow_origins=["*"]` configured for CORS middleware, allowing any origin to make cross-origin requests to the API.
**Learning:** This existed because it's the simplest way to get a local frontend (like Streamlit on port 8501) to talk to the backend, but it introduces cross-site request forgery and data exfiltration risks in a deployed environment.
**Prevention:** Use an environment variable like `ALLOWED_ORIGINS` to configure origins securely per environment, defaulting to standard local ports (e.g., `http://localhost:8501`) when unset.
