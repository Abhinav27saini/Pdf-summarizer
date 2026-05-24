#!/usr/bin/env bash

# Resolve script directory to allow double-clicking from macOS Finder
cd "$(dirname "$0")" || exit 1

echo "======================================================================"
echo "  AI PDF Summarizer — Local Environment Bootstrap (macOS)"
echo "======================================================================"
echo ""

# 1. Verify Python Installation
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed or not in system PATH."
    echo "Please install Python 3.8+ using Homebrew or python.org."
    read -p "Press Enter to exit..."
    exit 1
fi

# Ensure Python version is compatible
py_version=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
major=$(echo "$py_version" | cut -d'.' -f1)
minor=$(echo "$py_version" | cut -d'.' -f2)

if [ "$major" -lt 3 ] || { [ "$major" -eq 3 ] && [ "$minor" -lt 8 ]; }; then
    echo "[ERROR] Python 3.8+ is required. Found Python $py_version."
    read -p "Press Enter to exit..."
    exit 1
fi
echo "[✓] Python $py_version detected."

# 2. Check for environment files
need_key=0
if [ ! -f ".env" ]; then
    echo "[INFO] Creating .env config from template..."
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
            # Strip spaces and quotes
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
    
    # Save parameters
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

# 3. Handle Python Virtual Environment Setup
if [ ! -d ".venv" ]; then
    echo "[INFO] Creating Python virtual environment (.venv)..."
    python3 -m venv .venv || { echo "[ERROR] Failed to create virtual environment."; exit 1; }
    echo "[✓] Virtual environment created."
fi

# 4. Activate Venv and Install requirements
echo "[INFO] Activating virtual environment and updating dependencies..."
source .venv/bin/activate
pip install --upgrade pip &> /dev/null
pip install -r requirements.txt || { echo "[ERROR] Dependency installation failed."; exit 1; }
echo "[✓] Packages successfully installed."

# 5. Check Ports
lsof -i :8000 -sTCP:LISTEN -t &> /dev/null && echo "[WARNING] Port 8000 (FastAPI) is occupied."
lsof -i :8501 -sTCP:LISTEN -t &> /dev/null && echo "[WARNING] Port 8501 (Streamlit) is occupied."

# 6. Mode Selection and Run Execution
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
    
    # Set up process trap to terminate backend on Streamlit exit/Ctrl+C
    trap 'echo "[INFO] Shutting down FastAPI Backend (PID $BACKEND_PID)..."; kill $BACKEND_PID 2>/dev/null' EXIT
    
    echo "[INFO] Waiting for API boot-up..."
    sleep 3
    
    echo "[INFO] Starting Streamlit..."
    streamlit run app.py --server.port 8501
else
    echo "[INFO] Starting Streamlit in Direct Mode..."
    streamlit run app.py --server.port 8501
fi
