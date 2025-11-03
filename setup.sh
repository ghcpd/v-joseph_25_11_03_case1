#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

if [ ! -d ".venv" ]; then
  echo "Creating virtual environment at .venv"
  python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt

echo
echo "Setup complete. Next steps:"
echo "1. Start Redis (docker run --rm -p 6379:6379 redis:7)"
echo "2. In one terminal: celery -A tasks worker --loglevel=info"
echo "3. Optional beat: celery -A tasks beat --loglevel=info"
echo "4. Run the API: python app.py"
