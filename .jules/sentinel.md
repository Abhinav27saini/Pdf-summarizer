## 2024-05-24 - Overly Permissive CORS Configuration
**Vulnerability:** CORS was configured with allow_origins=["*"] and allow_credentials=True, allowing any origin to send credentialed cross-origin requests.
**Learning:** FastAPI's CORSMiddleware reflects the Origin header dynamically when "*" is used with allow_credentials=True, which is a critical CSRF risk.
**Prevention:** Always restrict allow_origins to specific domains via environment variables, defaulting only to local development ports.
