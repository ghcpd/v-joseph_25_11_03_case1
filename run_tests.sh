#!/usr/bin/env bash
set -euo pipefail

source .venv/bin/activate || {
  echo "Virtual environment not found. Run setup.sh first." >&2
  exit 1
}

pytest -v test_files
