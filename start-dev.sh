#!/usr/bin/env bash

# Resolve working path directory
cd "$(dirname "$0")" || exit 1

echo "======================================================================"
echo "  AI PDF Summarizer — Local Environment Bootstrap (Linux)"
echo "======================================================================"
echo ""

# 1. Verify Python Installation
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed. Please install Python 3.8+."
    exit 1
fi

py_version=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
major=$(echo "$py_version" | cut -d'.' -f1)
minor=$(echo "$py_version" | cut -d'.' -f2)

if [ "$major" -lt 3 ] || { [ "$major" -eq 3 ] && [ "$minor" -lt 8 ]; }; then
    echo "[ERROR] Python 3.8+ is required. Found Python $py_version."
    exit 1
fi
echo "[✓] Python $py_version detected."

# 2. Check for environment files
need_key=0
if [ ! -f ".env" ]; then
    echo "[INFO] Creating .env from template..."
    cp .env.example .env
    need_key=1
else
    # Check if OPENAI_API_KEY is blank or placeholder
    api_key_configured=0
    while IFS= read -r line || [ -n "$line" ]; do
        # Ignore comments
        [[ "$line" =~ ^# ]] && continue
        if [[ "$line" =~ ^OPENAI_API_KEY=(.*)$ ]]; then
            val="${BASH_REMATCH[1]}"
            val=$(echo "$val" | tr -d ' "' )
            if [ -n "$val" ] && [ "$val" != "sk-your-openai-api-key-here" ]; then
                api_key_configured=1
            fi
        fi
    done < .env
    
    if [ "$api_key_configured" -eq 0 ]; then
        need_key=1
    fi
fi

if [ "$need_key" -eq 1 ]; then
    echo ""
    echo "======================================================================"
    echo "  [ACTION REQUIRED] API KEY CONFIGURATION"
    echo "======================================================================"
    echo "An OpenAI API Key is required for the summarizer features to work."
    read -p "Please enter your OpenAI API Key (starts with sk-): " user_key
    
    cat <<EOT > .env
# AI PDF Summarizer — Environment Variables
OPENAI_API_KEY=$user_key
API_HOST=0.0.0.0
API_PORT=8000
API_BASE_URL=http://localhost:8000
EOT
    echo "[✓] API Key written to .env."
    echo ""
else
    echo "[✓] Environment configuration file (.env) detected and configured."
fi

# 3. Setup Virtual Environment
if [ ! -d ".venv" ]; then
    echo "[INFO] Creating virtual environment (.venv)..."
    python3 -m venv .venv || { echo "[ERROR] Failed to create virtual env."; exit 1; }
fi

# 4. Activate Venv and Install packages
source .venv/bin/activate
pip install --upgrade pip &> /dev/null
pip install -r requirements.txt || { echo "[ERROR] Dependency installation failed."; exit 1; }
echo "[✓] Packages successfully installed."

# 5. Check Ports
python3 -c "import socket; s=socket.socket(); s.bind(('127.0.0.1', 8000))" &>/dev/null || echo "[WARNING] Port 8000 (FastAPI) is occupied."
python3 -c "import socket; s=socket.socket(); s.bind(('127.0.0.1', 8501))" &>/dev/null || echo "[WARNING] Port 8501 (Streamlit) is occupied."

# 6. Run Execution Mode
echo ""
echo "======================================================================"
echo "  SELECT RUNNING MODE"
echo "======================================================================"
echo "1) FastAPI Full-Stack Mode (Launches Backend API + Streamlit UI)"
echo "2) Standalone Direct Mode (Launches Streamlit UI only)"
echo ""
read -p "Select mode (1 or 2, default is 1): " mode_selection
mode_selection=${mode_selection:-1}

if [ "$mode_selection" -eq 1 ]; then
    echo "[INFO] Starting FastAPI Backend..."
    python3 main.py &
    BACKEND_PID=$!
    
    # Process trap on exit to kill FastAPI
    trap 'echo "[INFO] Terminating backend (PID $BACKEND_PID)..."; kill $BACKEND_PID 2>/dev/null' EXIT
    
    sleep 3
    echo "[INFO] Starting Streamlit..."
    streamlit run app.py --server.port 8501
else
    echo "[INFO] Starting Streamlit..."
    streamlit run app.py --server.port 8501
fi
