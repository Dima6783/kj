#!/usr/bin/env bash
# One-click launcher for Linux/macOS.
# Creates a venv (first run only), installs dependencies, and starts the server.
set -e

cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
    echo "==> Creating virtual environment..."
    python3 -m venv .venv
fi

echo "==> Activating virtual environment..."
source .venv/bin/activate

echo "==> Installing dependencies (this may take a minute on first run)..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

mkdir -p data

if [ ! -f ".admin_created" ]; then
    echo ""
    echo "==> No admin account found yet."
    read -p "Admin email: " ADMIN_EMAIL
    read -s -p "Admin password: " ADMIN_PASSWORD
    echo ""
    read -p "Admin full name: " ADMIN_NAME
    python seed.py "$ADMIN_EMAIL" "$ADMIN_PASSWORD" "$ADMIN_NAME"
    touch .admin_created
fi

echo ""
echo "==> Starting server at http://localhost:8000"
echo "==> Press Ctrl+C to stop."
uvicorn app.main:app --host 0.0.0.0 --port 8000
