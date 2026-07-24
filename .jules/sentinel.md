## 2024-06-25 - Fix overly permissive CORS configuration

**Vulnerability:** The FastAPI backend in `main.py` had an overly permissive CORS configuration `allow_origins=["*"]`, allowing any external website to make cross-origin requests to the API.

**Learning:** When securing CORS in a system composed of a FastAPI backend and a Streamlit frontend, removing `["*"]` must not break local frontend access. Using an empty list `[]` as a fallback when `ALLOWED_ORIGINS` is unset will break the Streamlit frontend running locally.

**Prevention:** Always use environment variables for security configuration and, specifically for CORS in environments expected to be run locally, default to the known local frontend ports (e.g., `http://localhost:8501`, `http://localhost:3000`) instead of an empty list when the environment variable is not explicitly set.