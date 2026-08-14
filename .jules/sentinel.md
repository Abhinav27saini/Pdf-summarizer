## 2024-06-11 - [CORS Configuration]
**Vulnerability:** Fast API implementation originally had `allow_origins=["*"]` configured.
**Learning:** This implies all domains are allowed to access this API which is very dangerous and allows CSRF to easily occur.
**Prevention:** Use environment variables like `ALLOWED_ORIGINS` to safely load the allowed domains for CORS.
