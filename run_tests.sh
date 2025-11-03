#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/.venv"

if [ -f "$VENV_DIR/bin/activate" ]; then
  source "$VENV_DIR/bin/activate"
elif [ -f "$VENV_DIR/Scripts/activate" ]; then
  source "$VENV_DIR/Scripts/activate"
else
  echo "Unable to activate virtual environment. Run setup.sh first." >&2
  exit 1
fi

export CELERY_TASK_ALWAYS_EAGER=1
export CELERY_TASK_EAGER_PROPAGATES=1
export CELERY_TASK_STORE_EAGER_RESULT=1

pytest "$PROJECT_DIR/test_files" -q
