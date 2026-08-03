## 2024-05-18 - Overly Permissive CORS Configuration
**Vulnerability:** The FastAPI backend used a wildcard `allow_origins=["*"]` in production.
**Learning:** This is a common pattern left over from local development. The developer added a comment to "Restrict in production" but didn't actually provide an automated way for production deployments to restrict the CORS configuration.
**Prevention:** Use environment variables like `ALLOWED_ORIGINS` to define valid origins, and default to specific local ports (e.g. `http://localhost:8501`, `http://localhost:3000`) instead of wildcards for safer fallback defaults.
