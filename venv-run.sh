#!/usr/bin/env bash
set -euo pipefail

# Project root and defaults
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${VENV_DIR:-${PROJECT_ROOT}/pet-doll-env}"
PYTHON_BIN="${PYTHON_BIN:-python3}"
REQUIREMENTS_FILE="${REQUIREMENTS_FILE:-${PROJECT_ROOT}/requirements.txt}"

# Create venv if missing
if [ ! -d "${VENV_DIR}" ]; then
  echo "[INFO] Creating virtual environment at ${VENV_DIR}"
  "${PYTHON_BIN}" -m venv "${VENV_DIR}"
fi

# Activate venv
# shellcheck source=/dev/null
source "${VENV_DIR}/bin/activate"

# Ensure basic tooling
python -m pip install --upgrade pip setuptools wheel >/dev/null

# Install dependencies if requirements.txt exists
if [ -f "${REQUIREMENTS_FILE}" ]; then
  echo "[INFO] Installing dependencies from ${REQUIREMENTS_FILE}"
  pip install -r "${REQUIREMENTS_FILE}"
fi

# If arguments are provided, run them inside the venv. Otherwise open a shell
if [ "$#" -gt 0 ]; then
  echo "[INFO] Running inside venv: $*"
  exec "$@"
else
  echo "[INFO] Dropping into venv shell. To exit, type: exit"
  exec "${SHELL:-/bin/bash}"
fi


