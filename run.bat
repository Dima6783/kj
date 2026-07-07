@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

if not exist ".venv" (
    echo ==^> Creating virtual environment...
    python -m venv .venv
)

echo ==^> Activating virtual environment...
call .venv\Scripts\activate.bat

echo ==^> Installing dependencies (this may take a minute on first run)...
python -m pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

if not exist "data" mkdir data

if not exist ".admin_created" (
    echo.
    echo ==^> No admin account found yet.
    set /p ADMIN_EMAIL="Admin email: "
    set /p ADMIN_PASSWORD="Admin password: "
    set /p ADMIN_NAME="Admin full name: "
    python seed.py "!ADMIN_EMAIL!" "!ADMIN_PASSWORD!" "!ADMIN_NAME!"
    echo done > .admin_created
)

echo.
echo ==^> Starting server at http://localhost:8000
echo ==^> Press Ctrl+C to stop.
uvicorn app.main:app --host 0.0.0.0 --port 8000

pause
