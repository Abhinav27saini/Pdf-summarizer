## 2024-05-31 - Overly permissive CORS configuration

**Vulnerability:** The FastAPI backend used `allow_origins=["*"]`, enabling any external domain to make requests to the API when deployed.
**Learning:** Hardcoding wildcard CORS settings is common during rapid development but poses a security risk in production environments.
**Prevention:** Always externalize CORS configuration (e.g., using an environment variable like `ALLOWED_ORIGINS`) to strictly allow requests only from trusted frontend domains. Default to an empty list when the environment variable is missing to ensure a secure fallback.
