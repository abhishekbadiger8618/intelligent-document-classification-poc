@echo off
setlocal enabledelayedexpansion
title Alpha Innovation - Document Classification POC Dev Server
cd /d "%~dp0"

echo ============================================================================
echo   Intelligent Document Classification System - Dev Server Launcher
echo   Alpha Innovation Private Limited ^| Educational Prototype POC
echo ============================================================================
echo.

REM 1. Locate Python executable
set "PY_CMD="
if exist ".venv\Scripts\python.exe" (
    set "PY_CMD=.venv\Scripts\python.exe"
) else (
    where python >nul 2>nul
    if !errorlevel! equ 0 (
        set "PY_CMD=python"
    )
)

if "%PY_CMD%"=="" (
    echo [ERROR] Python was not found in .venv or system PATH.
    echo Please install Python 3.10+ and try again.
    pause
    exit /b 1
)

REM 2. Create .venv if it doesn't exist yet
if not exist ".venv\Scripts\python.exe" (
    echo [1/4] Creating local virtual environment in .venv ...
    %PY_CMD% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
)

set "VENV_PY=.venv\Scripts\python.exe"

REM 3. Ensure dependencies are installed
"%VENV_PY%" -c "import flask, sklearn, pandas, numpy, nltk, joblib, pypdf" >nul 2>nul
if errorlevel 1 (
    echo [2/4] Installing dependencies from requirements.txt ...
    "%VENV_PY%" -m pip install --retries 5 --timeout 60 -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Dependency installation failed. Check internet connection.
        pause
        exit /b 1
    )
) else (
    echo [2/4] Dependencies verified in .venv.
)

REM 4. Ensure benchmark dataset exists
if not exist "data\documents_dataset.csv" (
    echo [3/4] Generating benchmark document dataset ...
    "%VENV_PY%" generate_dataset.py
) else (
    echo [3/4] Benchmark dataset ready.
)

REM 5. Run unit tests quick verification
echo [4/4] Running 8 automated unit tests ...
"%VENV_PY%" -m unittest test_doc_classifier.py -v
if errorlevel 1 (
    echo.
    echo [WARNING] Some unit tests failed! Review output above.
    pause
)

echo.
echo Starting Flask dev server at http://127.0.0.1:5000 (Auto-reload enabled)
echo Press Ctrl+C to stop the server.
echo.

REM Open browser after 2 seconds in background
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:5000"

"%VENV_PY%" app.py
if errorlevel 1 (
    echo.
    echo [ERROR] Server exited unexpectedly.
    pause
)
endlocal
