"""
app.py
-------
Streamlit frontend for the AI-powered PDF Summarizer.

Features:
  - Modern dark-mode-friendly UI with custom CSS
  - Drag-and-drop PDF upload
  - Real-time processing with animated spinner
  - Tabbed summary cards (Concise / Detailed / Bullets / Insights / Keywords)
  - Copy-to-clipboard support
  - Download as TXT and PDF
  - Summary length & language selector
  - Chat with PDF (multi-turn conversation)
  - History sidebar
  - Fully client-side calls to the FastAPI backend OR direct pipeline (offline mode)

Run:
  streamlit run app.py
"""

import os
import sys
import asyncio
import json
import time
import datetime
import logging
import io
import hashlib
from typing import Dict, Any, List, Optional

import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path for direct imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------------------
# Page configuration (MUST be the first Streamlit call)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI PDF Summarizer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get help": None,
        "Report a bug": None,
        "About": "AI-Powered PDF Summarizer — Powered by OpenAI & Streamlit",
    },
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Custom CSS — Modern dark-friendly design
# ---------------------------------------------------------------------------
CUSTOM_CSS = """
<style>
/* ── Google Font ─────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Root Variables ──────────────────────────────────────────────────── */
:root {
  --bg-primary: #0f1117;
  --bg-secondary: #1a1d2e;
  --bg-card: #1e2235;
  --bg-card-hover: #252a40;
  --accent-primary: #6c63ff;
  --accent-secondary: #48cae4;
  --accent-green: #06d6a0;
  --accent-orange: #f77f00;
  --accent-pink: #e91e8c;
  --text-primary: #e8eaf6;
  --text-secondary: #9ba3c0;
  --border: rgba(108, 99, 255, 0.25);
  --shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
  --radius: 16px;
  --radius-sm: 10px;
}

/* ── Base Reset ──────────────────────────────────────────────────────── */
* { font-family: 'Inter', sans-serif !important; box-sizing: border-box; }

html, body, [class*="css"] {
  background-color: var(--bg-primary) !important;
  color: var(--text-primary) !important;
}

/* ── Main App Container ──────────────────────────────────────────────── */
.main .block-container {
  padding: 2rem 2.5rem 3rem !important;
  max-width: 1200px !important;
  background: var(--bg-primary) !important;
}

/* ── Sidebar ─────────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
  background: var(--bg-secondary) !important;
  border-right: 1px solid var(--border) !important;
}

[data-testid="stSidebar"] > div:first-child {
  padding-top: 1.5rem;
}

/* ── Hero Header ─────────────────────────────────────────────────────── */
.hero-header {
  text-align: center;
  padding: 3rem 2rem 2rem;
  background: linear-gradient(135deg, rgba(108,99,255,0.12) 0%, rgba(72,202,228,0.08) 100%);
  border-radius: var(--radius);
  border: 1px solid var(--border);
  margin-bottom: 2rem;
  position: relative;
  overflow: hidden;
}

.hero-header::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle at 30% 20%, rgba(108,99,255,0.08) 0%, transparent 50%),
              radial-gradient(circle at 70% 80%, rgba(72,202,228,0.06) 0%, transparent 50%);
  pointer-events: none;
}

.hero-title {
  font-size: 3rem;
  font-weight: 800;
  background: linear-gradient(135deg, #6c63ff 0%, #48cae4 50%, #06d6a0 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0;
  line-height: 1.2;
}

.hero-subtitle {
  font-size: 1.15rem;
  color: var(--text-secondary);
  margin-top: 0.75rem;
  font-weight: 400;
}

.hero-badges {
  display: flex;
  justify-content: center;
  gap: 0.75rem;
  margin-top: 1.5rem;
  flex-wrap: wrap;
}

.badge {
  background: rgba(108, 99, 255, 0.15);
  border: 1px solid rgba(108, 99, 255, 0.35);
  color: #a89fff;
  padding: 0.3rem 0.85rem;
  border-radius: 20px;
  font-size: 0.78rem;
  font-weight: 500;
  letter-spacing: 0.02em;
}

/* ── Upload Zone ─────────────────────────────────────────────────────── */
.upload-zone {
  background: linear-gradient(135deg, rgba(108,99,255,0.06) 0%, rgba(72,202,228,0.04) 100%);
  border: 2px dashed var(--accent-primary);
  border-radius: var(--radius);
  padding: 2.5rem;
  text-align: center;
  transition: all 0.3s ease;
  margin-bottom: 1.5rem;
}

.upload-zone:hover {
  border-color: var(--accent-secondary);
  background: rgba(108, 99, 255, 0.1);
}

.upload-icon { font-size: 3rem; margin-bottom: 0.5rem; }
.upload-text { font-size: 1.1rem; font-weight: 500; color: var(--text-secondary); }

/* ── Summary Cards ───────────────────────────────────────────────────── */
.summary-card {
  background: var(--bg-card);
  border-radius: var(--radius);
  padding: 1.75rem;
  border: 1px solid var(--border);
  margin-bottom: 1.25rem;
  box-shadow: var(--shadow);
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
  position: relative;
  overflow: hidden;
}

.summary-card::before {
  content: '';
  position: absolute;
  top: 0; left: 0;
  right: 0; height: 3px;
  background: linear-gradient(90deg, var(--card-accent-start, #6c63ff), var(--card-accent-end, #48cae4));
  border-radius: var(--radius) var(--radius) 0 0;
}

.summary-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 40px rgba(0,0,0,0.5);
  border-color: rgba(108, 99, 255, 0.4);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.card-icon { font-size: 1.5rem; }

.card-title {
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

.card-content {
  font-size: 0.97rem;
  line-height: 1.75;
  color: var(--text-secondary);
}

.card-content p { margin: 0; }

/* ── Bullet List ─────────────────────────────────────────────────────── */
.bullet-list { list-style: none; padding: 0; margin: 0; }
.bullet-item {
  display: flex;
  align-items: flex-start;
  gap: 0.6rem;
  padding: 0.55rem 0;
  border-bottom: 1px solid rgba(255,255,255,0.05);
  font-size: 0.95rem;
  color: var(--text-secondary);
  line-height: 1.6;
}
.bullet-item:last-child { border-bottom: none; }
.bullet-dot {
  color: var(--accent-primary);
  font-size: 1.1rem;
  margin-top: 0.1rem;
  flex-shrink: 0;
}

/* ── Keyword Pills ───────────────────────────────────────────────────── */
.keyword-container { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.25rem; }
.keyword-pill {
  background: linear-gradient(135deg, rgba(108,99,255,0.18), rgba(72,202,228,0.12));
  border: 1px solid rgba(108,99,255,0.3);
  color: #a89fff;
  padding: 0.3rem 0.85rem;
  border-radius: 20px;
  font-size: 0.82rem;
  font-weight: 500;
  transition: all 0.2s ease;
  cursor: default;
}
.keyword-pill:hover {
  background: rgba(108,99,255,0.3);
  border-color: var(--accent-primary);
  color: #d4d0ff;
  transform: translateY(-1px);
}

/* ── Insight Items ───────────────────────────────────────────────────── */
.insight-item {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  padding: 0.75rem 0.75rem;
  border-radius: var(--radius-sm);
  background: rgba(6, 214, 160, 0.05);
  border: 1px solid rgba(6, 214, 160, 0.12);
  margin-bottom: 0.6rem;
  font-size: 0.94rem;
  color: var(--text-secondary);
  line-height: 1.6;
}
.insight-num {
  background: linear-gradient(135deg, #06d6a0, #48cae4);
  color: #0f1117;
  font-weight: 700;
  font-size: 0.75rem;
  min-width: 22px;
  height: 22px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 0.1rem;
}

/* ── Action Items ────────────────────────────────────────────────────── */
.action-item {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  padding: 0.65rem 0.75rem;
  border-radius: var(--radius-sm);
  background: rgba(247, 127, 0, 0.05);
  border: 1px solid rgba(247, 127, 0, 0.15);
  margin-bottom: 0.55rem;
  font-size: 0.94rem;
  color: var(--text-secondary);
}
.action-check { color: #f77f00; font-size: 1rem; flex-shrink: 0; margin-top: 0.15rem; }

/* ── Stats Bar ───────────────────────────────────────────────────────── */
.stats-bar {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
  margin-bottom: 1.75rem;
}
.stat-chip {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 0.6rem 1.1rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.85rem;
}
.stat-icon { font-size: 1rem; }
.stat-label { color: var(--text-secondary); }
.stat-value { color: var(--text-primary); font-weight: 600; }

/* ── Chat Interface ──────────────────────────────────────────────────── */
.chat-container {
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border);
  padding: 1.5rem;
  margin-top: 1rem;
}

.chat-message {
  display: flex;
  gap: 0.85rem;
  margin-bottom: 1rem;
  align-items: flex-start;
}

.chat-avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1rem;
  flex-shrink: 0;
}

.avatar-user { background: linear-gradient(135deg, #6c63ff, #48cae4); }
.avatar-ai { background: linear-gradient(135deg, #06d6a0, #48cae4); }

.chat-bubble {
  background: rgba(255,255,255,0.05);
  border-radius: 12px;
  padding: 0.75rem 1rem;
  font-size: 0.92rem;
  line-height: 1.6;
  color: var(--text-secondary);
  flex: 1;
  border: 1px solid rgba(255,255,255,0.07);
}

.chat-bubble.user {
  background: rgba(108,99,255,0.1);
  border-color: rgba(108,99,255,0.2);
}

/* ── Processing Spinner ──────────────────────────────────────────────── */
.processing-steps {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.5rem;
  margin: 1rem 0;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.5rem 0;
  font-size: 0.92rem;
  color: var(--text-secondary);
}

.step-active { color: var(--accent-primary) !important; font-weight: 500; }
.step-done { color: var(--accent-green) !important; }

/* ── Buttons ─────────────────────────────────────────────────────────── */
.stButton > button {
  background: linear-gradient(135deg, #6c63ff 0%, #48cae4 100%) !important;
  color: white !important;
  border: none !important;
  border-radius: 10px !important;
  font-weight: 600 !important;
  font-size: 0.92rem !important;
  padding: 0.6rem 1.4rem !important;
  transition: all 0.25s ease !important;
  box-shadow: 0 4px 15px rgba(108, 99, 255, 0.35) !important;
}

.stButton > button:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 8px 25px rgba(108, 99, 255, 0.5) !important;
}

/* ── File Uploader ───────────────────────────────────────────────────── */
[data-testid="stFileUploader"] {
  background: rgba(108, 99, 255, 0.05) !important;
  border-radius: var(--radius) !important;
  border: 2px dashed rgba(108, 99, 255, 0.4) !important;
}

/* ── Selectbox & Slider ──────────────────────────────────────────────── */
.stSelectbox > div > div,
.stSlider > div {
  background: var(--bg-card) !important;
  border-color: var(--border) !important;
  color: var(--text-primary) !important;
}

/* ── Text Input ──────────────────────────────────────────────────────── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
  background: var(--bg-card) !important;
  border-color: var(--border) !important;
  color: var(--text-primary) !important;
  border-radius: var(--radius-sm) !important;
}

/* ── Expander ────────────────────────────────────────────────────────── */
.streamlit-expanderHeader {
  background: var(--bg-card) !important;
  border-radius: var(--radius-sm) !important;
  font-weight: 600 !important;
  color: var(--text-primary) !important;
}

/* ── Tab styling ─────────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
  background: var(--bg-secondary) !important;
  border-radius: 12px;
  gap: 4px;
  padding: 4px;
  border: 1px solid var(--border);
}

.stTabs [data-baseweb="tab"] {
  background: transparent !important;
  color: var(--text-secondary) !important;
  border-radius: 8px !important;
  font-weight: 500 !important;
  font-size: 0.88rem !important;
  transition: all 0.2s ease !important;
}

.stTabs [aria-selected="true"] {
  background: linear-gradient(135deg, rgba(108,99,255,0.3), rgba(72,202,228,0.2)) !important;
  color: var(--text-primary) !important;
}

/* ── Progress Bar ────────────────────────────────────────────────────── */
.stProgress > div > div > div {
  background: linear-gradient(90deg, #6c63ff, #48cae4) !important;
}

/* ── Success/Error/Warning ───────────────────────────────────────────── */
.stSuccess {
  background: rgba(6, 214, 160, 0.1) !important;
  border: 1px solid rgba(6, 214, 160, 0.3) !important;
  border-radius: var(--radius-sm) !important;
  color: #06d6a0 !important;
}

.stError {
  background: rgba(233, 30, 140, 0.1) !important;
  border: 1px solid rgba(233, 30, 140, 0.3) !important;
  border-radius: var(--radius-sm) !important;
}

.stWarning {
  background: rgba(247, 127, 0, 0.1) !important;
  border: 1px solid rgba(247, 127, 0, 0.3) !important;
  border-radius: var(--radius-sm) !important;
}

/* ── History Card ────────────────────────────────────────────────────── */
.history-card {
  background: var(--bg-card);
  border-radius: 12px;
  padding: 1rem;
  border: 1px solid var(--border);
  margin-bottom: 0.75rem;
  cursor: pointer;
  transition: all 0.2s ease;
}
.history-card:hover {
  border-color: var(--accent-primary);
  background: var(--bg-card-hover);
}
.history-filename { font-size: 0.9rem; font-weight: 600; color: var(--text-primary); }
.history-meta { font-size: 0.78rem; color: var(--text-secondary); margin-top: 0.25rem; }

/* ── Divider ─────────────────────────────────────────────────────────── */
.custom-divider {
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--border), transparent);
  margin: 2rem 0;
}

/* ── Footer ──────────────────────────────────────────────────────────── */
.app-footer {
  text-align: center;
  color: var(--text-secondary);
  font-size: 0.8rem;
  padding: 2rem 0 1rem;
  opacity: 0.6;
}

/* ── Animations ──────────────────────────────────────────────────────── */
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(20px); }
  to   { opacity: 1; transform: translateY(0); }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50%       { opacity: 0.5; }
}

@keyframes shimmer {
  0%   { background-position: -200% center; }
  100% { background-position:  200% center; }
}

.fade-in-up  { animation: fadeInUp 0.5s ease forwards; }
.pulse-anim  { animation: pulse 1.5s ease infinite; }

.shimmer-text {
  background: linear-gradient(90deg, #6c63ff 0%, #48cae4 50%, #06d6a0 75%, #6c63ff 100%);
  background-size: 200% auto;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: shimmer 3s linear infinite;
}

/* ── Scrollbar ───────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb {
  background: rgba(108, 99, 255, 0.4);
  border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover { background: var(--accent-primary); }
</style>
"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def inject_css():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def card_html(icon: str, title: str, content_html: str, accent_start: str = "#6c63ff", accent_end: str = "#48cae4") -> str:
    """Build a summary card HTML block."""
    return f"""
    <div class="summary-card fade-in-up" style="--card-accent-start:{accent_start}; --card-accent-end:{accent_end}">
      <div class="card-header">
        <span class="card-icon" aria-hidden="true">{icon}</span>
        <h3 class="card-title">{title}</h3>
      </div>
      <div class="card-content">{content_html}</div>
    </div>"""


def bullet_list_html(items: List[str]) -> str:
    """Build an HTML bullet list from items."""
    if not items:
        return "<p style='color:#555;font-style:italic'>No items found.</p>"
    items_html = "".join(
        f'<li class="bullet-item"><span class="bullet-dot" aria-hidden="true">▸</span><span>{item}</span></li>'
        for item in items
    )
    return f'<ul class="bullet-list">{items_html}</ul>'


def insight_list_html(items: List[str]) -> str:
    """Build an HTML insight list with numbered circles."""
    if not items:
        return "<p style='color:#555;font-style:italic'>No insights found.</p>"
    html_str = ""
    for i, item in enumerate(items, 1):
        html_str += f"""
        <div class="insight-item">
          <div class="insight-num" aria-hidden="true">{i}</div>
          <span>{item}</span>
        </div>"""
    return html_str


def keyword_pills_html(keywords: List[str]) -> str:
    """Build keyword pills HTML."""
    if not keywords:
        return "<p style='color:#555;font-style:italic'>No keywords extracted.</p>"
    pills = "".join(f'<span class="keyword-pill">{kw}</span>' for kw in keywords)
    return f'<div class="keyword-container" role="group" aria-label="Keywords">{pills}</div>'


def action_items_html(items: List[str]) -> str:
    """Build action items HTML."""
    if not items:
        return "<p style='color:#9ba3c0;font-style:italic'>No action items identified in this document.</p>"
    html_str = ""
    for item in items:
        html_str += f"""
        <div class="action-item">
          <span class="action-check" aria-hidden="true">☑</span>
          <span>{item}</span>
        </div>"""
    return html_str


def stats_bar_html(data: Dict[str, Any]) -> str:
    """Build stats bar HTML from summary data."""
    stats = [
        ("📄", "Pages", str(data.get("page_count", "N/A"))),
        ("📝", "Words", f"{data.get('word_count', 0):,}"),
        ("🧩", "Chunks", str(data.get("chunk_count", 1))),
        ("🌐", "Language", data.get("language", "English")),
        ("🤖", "Model", data.get("model_used", "gpt-3.5-turbo")),
        ("⚡", "Time", f"{data.get('processing_time_sec', 0):.1f}s"),
    ]
    chips = "".join(
        f"""<div class="stat-chip">
              <span class="stat-icon" aria-hidden="true">{icon}</span>
              <span class="stat-label">{label}:</span>
              <span class="stat-value">{value}</span>
            </div>"""
        for icon, label, value in stats
    )
    return f'<div class="stats-bar" role="group" aria-label="Document Statistics">{chips}</div>'


def run_async(coro):
    """Run an async coroutine from sync context."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # Streamlit runs in a thread — use asyncio.run in a new thread
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(asyncio.run, coro)
                return future.result()
        else:
            return loop.run_until_complete(coro)
    except RuntimeError:
        return asyncio.run(coro)


def compute_hash(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------

def init_session_state():
    defaults = {
        "summary_result": None,
        "extracted_text": "",
        "current_filename": "",
        "current_file_hash": "",
        "history": [],           # List of past summary dicts
        "chat_history": [],      # List of {role, content} dicts
        "processing": False,
        "error_message": "",
        "api_mode": "direct",    # 'direct' or 'api'
        "show_chat": False,
    }
    for key, default in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

def render_sidebar():
    with st.sidebar:
        st.markdown(
            "<h2 style='color:#6c63ff;font-weight:800;margin-bottom:0.25rem'>⚙️ Settings</h2>",
            unsafe_allow_html=True,
        )
        st.markdown("<hr style='border-color:rgba(108,99,255,0.2);margin:0.5rem 0 1.25rem'/>", unsafe_allow_html=True)

        # API Key
        api_key_env = os.getenv("OPENAI_API_KEY", "")
        api_key_input = st.text_input(
            "🔑 OpenAI API Key",
            value=api_key_env if api_key_env else "",
            type="password",
            help="Enter your OpenAI API key. Also configurable via .env file.",
        )
        if api_key_input:
            os.environ["OPENAI_API_KEY"] = api_key_input

        st.markdown("<br/>", unsafe_allow_html=True)

        # Model selection
        model = st.selectbox(
            "🤖 AI Model",
            ["gpt-3.5-turbo", "gpt-4o-mini", "gpt-4o", "gpt-4-turbo"],
            index=0,
            help="GPT-3.5-turbo is fastest and most cost-effective. GPT-4o gives best quality.",
        )

        # Summary length
        length = st.select_slider(
            "📏 Summary Length",
            options=["short", "medium", "long"],
            value="medium",
            help="Controls verbosity of all summary sections.",
        )

        # Language
        language_options = [
            "auto", "English", "Spanish", "French", "German",
            "Portuguese", "Italian", "Chinese", "Japanese", "Arabic", "Hindi",
        ]
        language = st.selectbox(
            "🌍 Output Language",
            language_options,
            index=0,
            help="Language for the AI-generated summaries. 'auto' detects from document.",
        )

        # OCR toggle
        use_ocr = st.toggle("🔍 Enable OCR Fallback", value=True,
                            help="Enable OCR for scanned/image-only PDFs (requires pytesseract + Poppler).")

        st.markdown("<br/>", unsafe_allow_html=True)

        # Mode selector
        mode = st.radio(
            "🔌 Processing Mode",
            ["Direct (no server)", "Via FastAPI (localhost:8000)"],
            help="Direct mode runs the pipeline in-process. API mode calls your FastAPI backend.",
        )
        st.session_state.api_mode = "api" if "FastAPI" in mode else "direct"

        st.markdown("<br/>", unsafe_allow_html=True)

        # History sidebar
        if st.session_state.history:
            st.markdown(
                "<h3 style='color:#9ba3c0;font-size:0.95rem;font-weight:700;margin-bottom:0.75rem'>📚 History</h3>",
                unsafe_allow_html=True,
            )
            for i, entry in enumerate(reversed(st.session_state.history[-5:])):
                ts = entry.get("timestamp", "")
                fn = entry.get("filename", "document.pdf")
                # Short filename
                fn_short = fn if len(fn) <= 22 else fn[:19] + "..."
                col1, col2 = st.columns([3, 1])
                with col1:
                    if st.button(f"📄 {fn_short}", key=f"hist_{i}", help=f"Load summary for {fn}", use_container_width=True):
                        st.session_state.summary_result = entry.get("result")
                        st.session_state.current_filename = fn
                        st.session_state.extracted_text = entry.get("text", "")
                        st.rerun()
                with col2:
                    st.caption(ts[11:16] if len(ts) > 11 else "")

            if st.button("🗑️ Clear History", help="Delete all document history", use_container_width=True):
                st.session_state.history = []
                st.rerun()

        st.markdown(
            "<div class='app-footer'>Made with ❤️ using<br/>Streamlit & OpenAI</div>",
            unsafe_allow_html=True,
        )

    return model, length, language, use_ocr


# ---------------------------------------------------------------------------
# Main processing pipeline (direct mode)
# ---------------------------------------------------------------------------

def process_pdf_direct(file_bytes: bytes, filename: str, model: str, length: str, language: str, use_ocr: bool) -> Dict[str, Any]:
    """Process PDF directly in-process (no API server needed)."""
    from utils.file_utils import save_temp_file, delete_temp_file, compute_file_hash
    from services.pdf_service import extract_pdf_text
    from services.summarization_service import summarize_text
    from services.cache_service import summary_cache
    from utils.text_utils import sanitize_text

    file_hash = compute_file_hash(file_bytes)
    cache_key = f"{file_hash}:{length}:{language}:{model}"

    cached = summary_cache.get(cache_key)
    if cached:
        return {**cached, "cached": True}

    temp_path = save_temp_file(file_bytes)
    try:
        extraction = extract_pdf_text(temp_path, ocr_fallback=use_ocr)

        if extraction.error and not extraction.full_text.strip():
            raise ValueError(f"Text extraction failed: {extraction.error}")

        clean_text = sanitize_text(extraction.full_text)
        if not clean_text.strip():
            raise ValueError(
                "No readable text found. The PDF may be scanned, encrypted, or image-only."
            )

        summary = run_async(
            summarize_text(
                text=clean_text,
                page_count=extraction.page_count,
                length=length,
                language=language,
                model=model,
            )
        )

        result = {
            "success": True,
            "filename": filename,
            "file_hash": file_hash,
            "cached": False,
            "page_count": extraction.page_count,
            "word_count": summary.word_count,
            "chunk_count": summary.chunk_count,
            "language": summary.language,
            "model_used": summary.model_used,
            "processing_time_sec": summary.processing_time_sec,
            "concise_summary": summary.concise_summary,
            "detailed_summary": summary.detailed_summary,
            "bullet_points": summary.bullet_points,
            "key_insights": summary.key_insights,
            "keywords": summary.keywords,
            "action_items": summary.action_items,
            "warnings": extraction.warnings + summary.warnings,
            "extracted_text": clean_text,
        }

        summary_cache.set(cache_key, result)
        return result

    finally:
        delete_temp_file(temp_path)


def process_pdf_via_api(file_bytes: bytes, filename: str, model: str, length: str, language: str, use_ocr: bool) -> Dict[str, Any]:
    """Process PDF by calling the FastAPI backend."""
    import requests

    api_base = os.getenv("API_BASE_URL", "http://localhost:8000")
    url = f"{api_base}/api/summarize"

    try:
        response = requests.post(
            url,
            files={"file": (filename, io.BytesIO(file_bytes), "application/pdf")},
            data={
                "length": length,
                "language": language,
                "model": model,
                "use_ocr": str(use_ocr).lower(),
            },
            timeout=300,
        )
        if response.status_code == 200:
            return response.json()
        else:
            detail = response.json().get("detail", response.text[:300])
            raise ValueError(f"API Error {response.status_code}: {detail}")
    except requests.exceptions.ConnectionError:
        raise ValueError(
            "Cannot connect to FastAPI backend at localhost:8000. "
            "Start it with: uvicorn main:app --reload\n"
            "Or switch to 'Direct' mode in the sidebar."
        )
    except requests.exceptions.Timeout:
        raise ValueError("Request timed out. The document may be too large.")


# ---------------------------------------------------------------------------
# Summary rendering
# ---------------------------------------------------------------------------

def render_summary(data: Dict[str, Any]):
    """Render all summary sections in a tabbed layout."""

    # Stats bar
    st.markdown(stats_bar_html(data), unsafe_allow_html=True)

    # Cached badge
    if data.get("cached"):
        st.info("⚡ Results loaded from cache (no API call made)")

    # Warnings
    for w in data.get("warnings", []):
        st.warning(f"⚠️ {w}")

    # Download buttons row
    col_dl1, col_dl2, col_spacer = st.columns([1, 1, 3])
    with col_dl1:
        from utils.export_utils import export_as_txt_bytes
        txt_bytes = export_as_txt_bytes(data, data.get("filename", "document.pdf"))
        st.download_button(
            label="📥 Download TXT",
            help="Download the complete summary report as a plain text file",
            data=txt_bytes,
            file_name=f"summary_{data.get('filename', 'doc').replace('.pdf', '')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with col_dl2:
        from utils.export_utils import export_as_pdf_bytes
        pdf_bytes = export_as_pdf_bytes(data, data.get("filename", "document.pdf"))
        if pdf_bytes:
            st.download_button(
                label="📄 Download PDF",
                help="Download the complete summary report as a styled PDF file",
                data=pdf_bytes,
                file_name=f"summary_{data.get('filename', 'doc').replace('.pdf', '')}_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        else:
            st.button("📄 PDF Export (install fpdf2)", help="PDF export requires the fpdf2 package", disabled=True, use_container_width=True)

    st.markdown("<div class='custom-divider'></div>", unsafe_allow_html=True)

    # Tabbed summary view
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📌 Concise", "📄 Detailed", "🔹 Bullets", "💡 Insights", "🏷️ Keywords", "✅ Actions"
    ])

    with tab1:
        st.markdown(
            card_html(
                "📌", "Concise Summary",
                f"<p>{data.get('concise_summary', 'No summary available.')}</p>",
                "#6c63ff", "#48cae4",
            ),
            unsafe_allow_html=True,
        )
        _copy_button("concise_copy", data.get("concise_summary", ""))

    with tab2:
        detailed = data.get("detailed_summary", "No detailed summary available.")
        # Split into paragraphs for better display
        paras = [p.strip() for p in detailed.split("\n\n") if p.strip()]
        content_html = "".join(f"<p style='margin-bottom:0.9rem'>{p}</p>" for p in paras) or f"<p>{detailed}</p>"
        st.markdown(
            card_html("📄", "Detailed Summary", content_html, "#48cae4", "#06d6a0"),
            unsafe_allow_html=True,
        )
        _copy_button("detailed_copy", detailed)

    with tab3:
        bullets = data.get("bullet_points", [])
        st.markdown(
            card_html("🔹", "Bullet Point Highlights", bullet_list_html(bullets), "#06d6a0", "#f77f00"),
            unsafe_allow_html=True,
        )
        if bullets:
            _copy_button("bullets_copy", "\n".join(f"• {b}" for b in bullets))

    with tab4:
        insights = data.get("key_insights", [])
        st.markdown(
            card_html("💡", "Key Insights", insight_list_html(insights), "#f77f00", "#e91e8c"),
            unsafe_allow_html=True,
        )
        if insights:
            _copy_button("insights_copy", "\n".join(f"{i}. {ins}" for i, ins in enumerate(insights, 1)))

    with tab5:
        keywords = data.get("keywords", [])
        st.markdown(
            card_html("🏷️", "Keywords & Topics", keyword_pills_html(keywords), "#e91e8c", "#6c63ff"),
            unsafe_allow_html=True,
        )
        if keywords:
            _copy_button("keywords_copy", ", ".join(keywords))

    with tab6:
        actions = data.get("action_items", [])
        st.markdown(
            card_html("✅", "Action Items", action_items_html(actions), "#48cae4", "#06d6a0"),
            unsafe_allow_html=True,
        )
        if actions:
            _copy_button("actions_copy", "\n".join(f"☑ {a}" for a in actions))


def _copy_button(key: str, text: str):
    """Render a copy-to-clipboard button using Streamlit + JS injection."""
    escaped = text.replace("`", "\\`").replace("\\", "\\\\")
    copy_js = f"""
    <script>
    (function() {{
        function copyToClip() {{
            const text = `{escaped}`;
            navigator.clipboard.writeText(text).then(function() {{
                const btn = document.getElementById('{key}_btn');
                if (btn) {{
                    btn.innerText = '✅ Copied!';
                    setTimeout(() => btn.innerText = '📋 Copy', 2000);
                }}
            }});
        }}
        // Use a small delay to ensure DOM is ready
        setTimeout(() => {{
            const btn = document.getElementById('{key}_btn');
            if (btn) btn.addEventListener('click', copyToClip);
        }}, 300);
    }})();
    </script>
    <button id="{key}_btn" aria-label="Copy to clipboard" style="
        background: rgba(108,99,255,0.15);
        border: 1px solid rgba(108,99,255,0.3);
        color: #a89fff;
        padding: 0.35rem 0.85rem;
        border-radius: 8px;
        font-size: 0.8rem;
        cursor: pointer;
        transition: all 0.2s ease;
        margin-top: 0.5rem;
        font-family: Inter, sans-serif;
    "><span aria-hidden="true">📋</span> Copy</button>
    """
    st.markdown(copy_js, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Chat with PDF panel
# ---------------------------------------------------------------------------

def render_chat(extracted_text: str, model: str):
    """Render the Chat with PDF interface."""
    from services.summarization_service import chat_with_pdf

    st.markdown("<div class='custom-divider'></div>", unsafe_allow_html=True)
    st.markdown(
        "<h2 style='font-weight:800;background:linear-gradient(135deg,#6c63ff,#48cae4);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text'>💬 Chat with PDF</h2>",
        unsafe_allow_html=True,
    )
    st.caption("Ask questions about this document. The AI will answer based on the extracted content.")

    # Display chat history
    if st.session_state.chat_history:
        chat_html = '<div class="chat-container">'
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                chat_html += f"""
                <div class="chat-message">
                  <div class="chat-avatar avatar-user">👤</div>
                  <div class="chat-bubble user">{msg["content"]}</div>
                </div>"""
            else:
                chat_html += f"""
                <div class="chat-message">
                  <div class="chat-avatar avatar-ai">🤖</div>
                  <div class="chat-bubble">{msg["content"]}</div>
                </div>"""
        chat_html += "</div>"
        st.markdown(chat_html, unsafe_allow_html=True)

    # Input
    with st.form("chat_form", clear_on_submit=True):
        question = st.text_input(
            "Your question",
            placeholder="e.g. What are the main conclusions of this document?",
            label_visibility="collapsed",
        )
        col_send, col_clear = st.columns([2, 1])
        with col_send:
            submitted = st.form_submit_button("Send 💬", use_container_width=True)
        with col_clear:
            clear = st.form_submit_button("Clear Chat 🗑️", use_container_width=True)

    if clear:
        st.session_state.chat_history = []
        st.rerun()

    if submitted and question.strip():
        st.session_state.chat_history.append({"role": "user", "content": question})

        with st.spinner("Thinking..."):
            try:
                # Build history for context (exclude current question)
                history = [
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.chat_history[:-1]
                ]
                answer = run_async(
                    chat_with_pdf(
                        question=question,
                        context=extracted_text,
                        conversation_history=history,
                        model=model,
                    )
                )
                st.session_state.chat_history.append({"role": "assistant", "content": answer})
            except Exception as e:
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": f"❌ Error: {str(e)}",
                })

        st.rerun()


# ---------------------------------------------------------------------------
# Main App
# ---------------------------------------------------------------------------

def main():
    inject_css()
    init_session_state()

    # Sidebar settings
    model, length, language, use_ocr = render_sidebar()

    # Hero header
    st.markdown("""
    <div class="hero-header">
      <h1 class="hero-title">📄 AI PDF Summarizer</h1>
      <p class="hero-subtitle">
        Upload any PDF and get instant AI-powered summaries, insights, keywords, and more.
      </p>
      <div class="hero-badges">
        <span class="badge">⚡ Multi-format Summaries</span>
        <span class="badge">🔍 Smart Chunking</span>
        <span class="badge">🌍 Multilingual</span>
        <span class="badge">💬 Chat with PDF</span>
        <span class="badge">📥 Export Reports</span>
        <span class="badge">🔄 OCR Support</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # API key check
    if not os.getenv("OPENAI_API_KEY", ""):
        st.error(
            "🔑 **OpenAI API Key Required** — Enter your API key in the sidebar to enable AI summaries. "
            "Get one at [platform.openai.com](https://platform.openai.com/api-keys)."
        )

    # Upload section
    st.markdown(
        "<h2 style='font-weight:700;font-size:1.3rem;color:#e8eaf6;margin-bottom:1rem'>📂 Upload PDF Document</h2>",
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Drop your PDF here or click to browse",
        type=["pdf"],
        help="Maximum file size: 20 MB. Only .pdf files are accepted.",
        label_visibility="collapsed",
    )

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        file_size_mb = len(file_bytes) / (1024 * 1024)
        file_hash = compute_hash(file_bytes)

        # File info display
        col_info1, col_info2, col_info3, col_btn = st.columns([2, 1, 1, 1])
        with col_info1:
            st.markdown(f"**📄 {uploaded_file.name}**", unsafe_allow_html=True)
        with col_info2:
            st.caption(f"📦 {file_size_mb:.2f} MB")
        with col_info3:
            st.caption(f"🔑 {file_hash[:8]}...")
        with col_btn:
            summarize_clicked = st.button("✨ Summarize", help="Start analyzing and summarizing the uploaded document", use_container_width=True)

        # Validate on upload
        from utils.file_utils import validate_pdf_file
        is_valid, err_msg = validate_pdf_file(file_bytes, uploaded_file.name)
        if not is_valid:
            st.error(f"❌ {err_msg}")
            return

        st.success(f"✅ PDF uploaded successfully — {uploaded_file.name}")

        # Check if this is a new file
        if file_hash != st.session_state.current_file_hash:
            st.session_state.summary_result = None
            st.session_state.current_file_hash = file_hash
            st.session_state.current_filename = uploaded_file.name
            st.session_state.chat_history = []

        # Trigger summarization
        if summarize_clicked:
            if not os.getenv("OPENAI_API_KEY", ""):
                st.error("❌ Please enter your OpenAI API Key in the sidebar first.")
                return

            # Animated processing steps
            st.markdown("<br/>", unsafe_allow_html=True)

            with st.status("🔄 Processing your PDF...", expanded=True) as status:
                st.write("📖 Extracting text from PDF...")
                progress = st.progress(0)

                try:
                    progress.progress(15)
                    st.write("🧩 Chunking document intelligently...")
                    progress.progress(30)
                    st.write("🤖 Sending to AI for analysis...")
                    progress.progress(50)

                    # Process
                    if st.session_state.api_mode == "api":
                        result = process_pdf_via_api(file_bytes, uploaded_file.name, model, length, language, use_ocr)
                    else:
                        result = process_pdf_direct(file_bytes, uploaded_file.name, model, length, language, use_ocr)

                    progress.progress(90)
                    st.write("✨ Generating structured summaries...")
                    progress.progress(100)

                    # Store results
                    st.session_state.summary_result = result
                    st.session_state.extracted_text = result.get("extracted_text", "")

                    # Add to history
                    now = datetime.datetime.now().isoformat()
                    st.session_state.history.append({
                        "filename": uploaded_file.name,
                        "timestamp": now,
                        "result": result,
                        "text": result.get("extracted_text", ""),
                    })
                    # Keep only last 20 entries
                    st.session_state.history = st.session_state.history[-20:]

                    status.update(label="✅ Summarization complete!", state="complete")

                except Exception as e:
                    progress.progress(0)
                    status.update(label="❌ Processing failed", state="error")
                    st.error(f"**Error:** {str(e)}")
                    logger.exception(f"Processing error: {e}")
                    return

    # Render results
    if st.session_state.summary_result:
        st.markdown("<div class='custom-divider'></div>", unsafe_allow_html=True)

        st.markdown(
            "<h2 style='font-weight:800;font-size:1.4rem;background:linear-gradient(135deg,#6c63ff,#48cae4,#06d6a0);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;margin-bottom:1.25rem'>✨ Summary Results</h2>",
            unsafe_allow_html=True,
        )

        render_summary(st.session_state.summary_result)

        # Chat with PDF toggle
        st.markdown("<br/>", unsafe_allow_html=True)

        if st.session_state.extracted_text:
            show_chat = st.toggle("💬 Chat with this PDF", value=st.session_state.show_chat)
            st.session_state.show_chat = show_chat

            if show_chat:
                render_chat(st.session_state.extracted_text, model)
        else:
            st.info("ℹ️ Chat with PDF requires the document text. Re-process in Direct mode to enable it.")

    elif uploaded_file is None:
        # Empty state
        st.markdown("""
        <div style="text-align:center;padding:4rem 2rem;opacity:0.5">
          <div style="font-size:5rem">📄</div>
          <p style="font-size:1.1rem;margin-top:1rem;color:#9ba3c0">Upload a PDF to get started</p>
          <p style="font-size:0.88rem;color:#666">Supports text-based and scanned PDFs · Up to 20 MB</p>
        </div>
        """, unsafe_allow_html=True)

    # Footer
    st.markdown(
        "<div class='app-footer'>AI PDF Summarizer v1.0 &nbsp;•&nbsp; Built with FastAPI & Streamlit &nbsp;•&nbsp; Powered by OpenAI</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
