## 2024-05-24 - Overly Permissive CORS Configuration

**Vulnerability:** Found `allow_origins=["*"]` configured alongside `allow_credentials=True` in `main.py` FastAPI app initialization, which is a known insecure pattern exposing the API to Cross-Origin attacks and rejected by modern frameworks.

**Learning:** This existed because local development setups often bypass strict configurations for ease of use, forgetting to tighten them via environment variables before production.

**Prevention:** Always implement CORS utilizing environment variables like `ALLOWED_ORIGINS` for dynamic domain restriction, defaulting to secure, confined localhost ports for development instead of unrestrictive wildcards.
