#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/.venv"

if [ ! -d "$VENV_DIR" ]; then
  echo "Creating virtual environment at $VENV_DIR"
  python -m venv "$VENV_DIR"
fi

if [ -f "$VENV_DIR/bin/activate" ]; then
  # Linux/macOS/WSL
  source "$VENV_DIR/bin/activate"
elif [ -f "$VENV_DIR/Scripts/activate" ]; then
  # Windows Git Bash
  source "$VENV_DIR/Scripts/activate"
else
  echo "Unable to locate the virtual environment activation script." >&2
  exit 1
fi

pip install --upgrade pip
pip install -r "$PROJECT_DIR/requirements.txt"

echo "Environment is ready. Activate it with:"
echo "  source $VENV_DIR/bin/activate   # Linux/macOS/WSL"
echo "  source $VENV_DIR/Scripts/activate  # Windows Git Bash"
