#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${VENV_DIR:-${PROJECT_ROOT}/pet-doll-env}"
APP_ENTRY="${APP_ENTRY:-${PROJECT_ROOT}/main.py}"

# Default audio to PulseAudio unless overridden (avoids ALSA device contention)
export AUDIO_PLAYER="${AUDIO_PLAYER:-paplay}"
export AUDIO_DEVICE="${AUDIO_DEVICE:-plughw:0,0}"

if [ ! -d "${VENV_DIR}" ]; then
  echo "[ERROR] Virtual environment not found at ${VENV_DIR}." >&2
  echo "        Create it first or set VENV_DIR to the correct path." >&2
  exit 1
fi

# shellcheck source=/dev/null
source "${VENV_DIR}/bin/activate"

if [ ! -f "${APP_ENTRY}" ]; then
  echo "[ERROR] Entry file not found: ${APP_ENTRY}" >&2
  echo "        Set APP_ENTRY to your app's entrypoint if different." >&2
  exit 1
fi

exec python "${APP_ENTRY}" "$@"


