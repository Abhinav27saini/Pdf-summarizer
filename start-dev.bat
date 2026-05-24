@echo off
title AI PDF Summarizer Manager
setlocal enabledelayedexpansion

echo ======================================================================
echo   AI PDF Summarizer — Local Environment Bootstrap (Windows)
echo ======================================================================
echo.

:: 1. Check Python installation
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in system PATH.
    echo Please install Python 3.8+ and try again.
    pause
    exit /b 1
)

:: Verify Python version is acceptable
for /f "tokens=2 delims= " %%I in ('python --version') do (
    for /f "tokens=1,2 delims=." %%a in ("%%I") do (
        set /a "py_major=%%a"
        set /a "py_minor=%%b"
    )
)
if !py_major! LSS 3 (
    echo [ERROR] Python 3.8+ is required. Found Python !py_major!.!py_minor!.
    pause
    exit /b 1
)
if !py_major! EQU 3 (
    if !py_minor! LSS 8 (
        echo [ERROR] Python 3.8+ is required. Found Python !py_major!.!py_minor!.
        pause
        exit /b 1
    )
)
echo [✓] Python !py_major!.!py_minor! detected.

:: 2. Manage Environment Files (.env)
set "need_key=0"
if not exist ".env" (
    echo [INFO] Environment file .env not found. Creating from template...
    copy .env.example .env >nul
    set "need_key=1"
) else (
    rem Check if OPENAI_API_KEY is blank or placeholder
    set "api_key_configured=0"
    for /f "usebackq tokens=1,2 delims==" %%A in (".env") do (
        set "key=%%A"
        set "val=%%B"
        rem Strip leading/trailing spaces
        for /f "tokens=* delims= " %%x in ("!key!") do set "key=%%x"
        if "!key!" == "OPENAI_API_KEY" (
            if not "!val!" == "" (
                if not "!val!" == "sk-your-openai-api-key-here" (
                    set "api_key_configured=1"
                )
            )
        )
    )
    if "!api_key_configured!" == "0" (
        set "need_key=1"
    )
)

if "!need_key!" == "1" (
    echo.
    echo ======================================================================
    echo   [ACTION REQUIRED] API KEY CONFIGURATION
    echo ======================================================================
    echo An OpenAI API Key is required for the summarizer features to work.
    echo Please enter your OpenAI API Key [starts with sk-]:
    set /p user_key=""
    
    rem Clean quotes if any
    set "user_key=!user_key:"=!"
    
    rem Write to .env
    (
        echo # AI PDF Summarizer — Environment Variables
        echo OPENAI_API_KEY=!user_key!
        echo API_HOST=0.0.0.0
        echo API_PORT=8000
        echo API_BASE_URL=http://localhost:8000
    ) > .env
    echo [✓] API Key written to .env.
    echo.
) else (
    echo [✓] Environment configuration file [.env] detected and configured.
)

:: 3. Setup Virtual Environment
if not exist ".venv" (
    echo [INFO] Creating Python virtual environment - .venv ...
    python -m venv .venv
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo [✓] Virtual environment created.
)

:: 4. Activate Venv and Install Dependencies
echo [INFO] Activating virtual environment and updating dependencies...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip >nul 2>nul
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Dependency installation failed. Please check requirements.txt.
    pause
    exit /b 1
)
echo [✓] Dependencies successfully installed.

:: 5. Port Availability Validation
echo [INFO] Validating required ports...
netstat -o -an | findstr :8000 | findstr LISTENING >nul
if %errorlevel% equ 0 (
    echo [WARNING] Port 8000 [FastAPI default] is currently occupied.
)
netstat -o -an | findstr :8501 | findstr LISTENING >nul
if %errorlevel% equ 0 (
    echo [WARNING] Port 8501 [Streamlit default] is currently occupied.
)

:: 6. Launch Configuration Selection
echo.
echo ======================================================================
echo   SELECT RUNNING MODE
echo ======================================================================
echo 1) FastAPI Full-Stack Mode (Launches Backend API + Streamlit UI)
echo 2) Standalone Direct Mode (Launches Streamlit UI only)
echo.
set /p mode_selection="Select mode (1 or 2, default is 1): "

if "%mode_selection%" == "" set mode_selection=1

if "%mode_selection%" == "1" (
    echo [INFO] Starting FastAPI Backend on http://localhost:8000...
    rem Launch Backend in separate cmd window
    start "AI PDF Summarizer Backend (FastAPI)" cmd /k "title FastAPI Backend && call .venv\Scripts\activate.bat && python main.py"
    
    echo [INFO] Waiting for FastAPI Backend to initialize...
    timeout /t 3 /nobreak >nul
    
    echo [INFO] Starting Streamlit Frontend on http://localhost:8501...
    streamlit run app.py --server.port 8501
) else (
    echo [INFO] Starting Streamlit Frontend in Direct mode...
    streamlit run app.py --server.port 8501
)

pause
