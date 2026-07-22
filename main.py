"""
main.py
--------
FastAPI application entry point.

Usage:
  python main.py
  OR
  uvicorn main:app --reload --port 8000
"""

import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# Import routes after env is loaded
from api.routes import router


# ---------------------------------------------------------------------------
# App lifecycle
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown logic."""
    logger.info("=" * 60)
    logger.info("  AI PDF Summarizer API starting up...")
    api_key = os.getenv("OPENAI_API_KEY", "")
    if api_key and len(api_key) > 10:
        logger.info("  ✓ OPENAI_API_KEY configured")
    else:
        logger.warning("  ✗ OPENAI_API_KEY not configured — AI features will fail!")
    logger.info("=" * 60)
    yield
    logger.info("API shutting down. Goodbye!")


# ---------------------------------------------------------------------------
# FastAPI app factory
# ---------------------------------------------------------------------------

app = FastAPI(
    title="AI PDF Summarizer API",
    description=(
        "Upload PDF documents and receive comprehensive AI-generated summaries "
        "including concise overview, detailed analysis, bullet points, key insights, "
        "keywords, and action items. Powered by OpenAI GPT models."
    ),
    version="1.0.0",
    contact={
        "name": "AI PDF Summarizer",
    },
    license_info={"name": "MIT"},
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# CORS — allow Streamlit frontend to call the API
# ---------------------------------------------------------------------------
# Security: Read allowed origins from environment to prevent unauthorized access
# Default to local development ports if not specified
allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "")
if allowed_origins_env:
    allowed_origins = [origin.strip() for origin in allowed_origins_env.split(",")]
else:
    allowed_origins = [
        "http://localhost:8501", # Default Streamlit port
        "http://localhost:3000", # Alternative/Live Preview port
        "http://127.0.0.1:8501",
        "http://127.0.0.1:3000",
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Mount API routes
# ---------------------------------------------------------------------------
app.include_router(router, prefix="/api")


# ---------------------------------------------------------------------------
# Root redirect
# ---------------------------------------------------------------------------
@app.get("/", tags=["Root"])
async def root():
    return JSONResponse({
        "message": "AI PDF Summarizer API",
        "docs": "/docs",
        "health": "/api/health",
        "summarize": "POST /api/summarize",
        "chat": "POST /api/chat",
    })


# ---------------------------------------------------------------------------
# Run directly
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))

    logger.info(f"Starting API server on http://{host}:{port}")
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info",
    )
