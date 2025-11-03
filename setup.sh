#!/usr/bin/env bash
set -euo pipefail

PYTHON=${PYTHON:-python3}
VENV_DIR=".venv"

echo "[1/5] Creating virtual environment ($VENV_DIR) if missing..."
if [ ! -d "$VENV_DIR" ]; then
  $PYTHON -m venv $VENV_DIR
fi

echo "[2/5] Activating virtual environment..."
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

echo "[3/5] Upgrading pip..."
pip install --upgrade pip

echo "[4/5] Installing requirements..."
pip install -r requirements.txt

cat <<EOF
[5/5] Setup complete.
Next steps:
  1. Ensure Redis server is running (redis-server)
  2. In one terminal: source .venv/bin/activate && celery -A tasks worker -l info
  3. (Optional) Another terminal: source .venv/bin/activate && celery -A tasks beat -l info
  4. Run Flask API: python app.py
EOF
