# 📄 AI PDF Summarizer

A **production-ready**, full-stack Python application that uses OpenAI's GPT models to intelligently extract, chunk, and summarize PDF documents — delivered as a beautiful Streamlit web interface backed by a FastAPI REST API.

---

## ✨ Features

| Feature | Details |
|---|---|
| 📤 **PDF Upload** | Drag-and-drop, max 20 MB, magic-byte validation |
| 📝 **Multi-format Summaries** | Concise · Detailed · Bullets · Insights · Keywords · Action Items |
| 🧩 **Smart Chunking** | Token-aware, paragraph-preserving, sentence-safe splits |
| 🤖 **Multi-step AI Pipeline** | Map-reduce: chunk → summarize → merge → final |
| 🌍 **Multilingual** | Auto-detect language or choose from 10+ languages |
| 💬 **Chat with PDF** | Multi-turn conversational Q&A about any uploaded document |
| 🔍 **OCR Fallback** | pytesseract + pdf2image for scanned/image-based PDFs |
| ⚡ **Caching** | MD5-keyed LRU cache prevents redundant API calls |
| 📥 **Export** | Download summary as formatted TXT or PDF report |
| 🔌 **Dual Mode** | Run directly in-process OR via FastAPI backend |
| 🎨 **Modern Dark UI** | Custom CSS with glassmorphism, gradients, animations |

---

## 🏗️ Project Structure

```
pdf summarizer/
│
├── app.py                       # Streamlit frontend
├── main.py                      # FastAPI backend
├── requirements.txt
├── .env                         # Your secrets (not committed)
├── .env.example                 # Template
│
├── api/
│   ├── __init__.py
│   └── routes.py                # POST /summarize  GET /health  POST /chat
│
├── services/
│   ├── __init__.py
│   ├── pdf_service.py           # PyPDF2 → pdfplumber → OCR fallback chain
│   ├── chunking_service.py      # Token-aware chunking (tiktoken)
│   ├── summarization_service.py # Async OpenAI pipeline + chat
│   └── cache_service.py         # LRU cache with TTL
│
└── utils/
    ├── __init__.py
    ├── file_utils.py            # Validation, temp files, secure cleanup
    ├── text_utils.py            # Sanitization, language detection
    └── export_utils.py          # TXT + PDF export
```

---

## 🚀 Quick Start

### 1. Clone & Set Up Environment

```bash
# Navigate to project directory
cd "pdf summarizer"

# Create a virtual environment (recommended)
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy the example .env
copy .env.example .env     # Windows
cp .env.example .env       # macOS/Linux

# Edit .env and add your OpenAI API key
OPENAI_API_KEY=sk-your-key-here
```

Get an API key at: https://platform.openai.com/api-keys

### 4. Run the App

#### Option A — Streamlit only (simplest)
```bash
streamlit run app.py
```
Open http://localhost:8501 and use **Direct mode** (default sidebar setting).

#### Option B — Full stack (FastAPI + Streamlit)
```bash
# Terminal 1 — Start FastAPI backend
uvicorn main:app --reload --port 8000

# Terminal 2 — Start Streamlit frontend
streamlit run app.py
```
Switch to **"Via FastAPI"** mode in the sidebar.

---

## 🌐 API Reference

### `GET /api/health`
```json
{
  "status": "ok",
  "message": "PDF Summarizer API is running.",
  "api_key_configured": true,
  "version": "1.0.0"
}
```

### `POST /api/summarize`

**Form fields:**
| Field | Type | Default | Description |
|---|---|---|---|
| `file` | PDF file | required | The PDF to summarize |
| `length` | string | `"medium"` | `"short"` / `"medium"` / `"long"` |
| `language` | string | `"auto"` | Output language or `"auto"` |
| `model` | string | `"gpt-3.5-turbo"` | OpenAI model name |
| `use_ocr` | bool | `true` | Enable OCR fallback |

**Response:**
```json
{
  "success": true,
  "filename": "report.pdf",
  "page_count": 12,
  "word_count": 4823,
  "chunk_count": 3,
  "language": "English",
  "model_used": "gpt-3.5-turbo",
  "processing_time_sec": 8.4,
  "concise_summary": "...",
  "detailed_summary": "...",
  "bullet_points": ["...", "..."],
  "key_insights": ["...", "..."],
  "keywords": ["...", "..."],
  "action_items": ["...", "..."],
  "cached": false,
  "warnings": []
}
```

### `POST /api/chat`
```json
{
  "question": "What are the main conclusions?",
  "context": "<extracted PDF text>",
  "conversation_history": [],
  "model": "gpt-3.5-turbo"
}
```

---

## 🔍 OCR Support (Optional)

For scanned / image-based PDFs:

1. Install Tesseract OCR: https://github.com/tesseract-ocr/tesseract
2. Install Poppler: https://poppler.freedesktop.org/
3. Enable the **OCR Fallback** toggle in the sidebar

---

## 🛡️ Security Notes

- Files are stored only as temp files and deleted immediately after processing
- File type is validated using both extension AND magic bytes (content sniffing)
- API keys are loaded from environment variables, never hardcoded
- CORS is configured (restrict `allow_origins` in production)

---

## 🧠 AI Models

| Model | Speed | Quality | Cost |
|---|---|---|---|
| `gpt-3.5-turbo` | ⚡ Fast | ★★★☆☆ | 💰 Low |
| `gpt-4o-mini` | ⚡ Fast | ★★★★☆ | 💰 Low |
| `gpt-4o` | 🐢 Moderate | ★★★★★ | 💰💰 High |
| `gpt-4-turbo` | 🐢 Moderate | ★★★★★ | 💰💰 High |

---

## 📦 Key Libraries

- **FastAPI** — High-performance async web framework
- **Streamlit** — Rapid ML/data app frontend
- **openai** — Official OpenAI Python client (async)
- **PyPDF2** — Primary PDF text extraction
- **pdfplumber** — Fallback PDF extraction (tables, complex layouts)
- **tiktoken** — OpenAI's tokenizer for accurate chunking
- **pytesseract** — OCR (optional)
- **fpdf2** — PDF export of summary reports
- **python-dotenv** — Environment variable management

---

## 📄 License

MIT License — use freely for personal and commercial projects.
