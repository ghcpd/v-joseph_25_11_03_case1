#!/usr/bin/env bash
set -euo pipefail

source .venv/bin/activate
pytest test_files
