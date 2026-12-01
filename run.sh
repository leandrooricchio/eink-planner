#!/usr/bin/env bash
# One-step launcher for Linux and macOS. On first run it creates .venv next to this file
# and installs eink-planner into it; afterwards it just runs it.
#
#   ./run.sh ui                      open the graphical interface in your browser
#   ./run.sh --year 2027 --lang pt   build from the command line (same options as eink-planner)
#   ./run.sh --help                  every option
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="$DIR/.venv"
STAMP="$VENV/.installed"

if [ ! -x "$VENV/bin/eink-planner" ] || [ "$DIR/pyproject.toml" -nt "$STAMP" ]; then
  PY="${PYTHON:-}"
  if [ -z "$PY" ]; then
    for c in python3 python; do
      if command -v "$c" >/dev/null 2>&1; then PY="$c"; break; fi
    done
  fi
  if [ -z "$PY" ] || ! "$PY" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then
    echo "eink-planner needs Python 3.10 or newer (https://www.python.org/downloads/)." >&2
    exit 1
  fi
  echo "Setting up $VENV (first run or after an update)..." >&2
  LOG="$VENV/install.log"
  { [ -d "$VENV" ] || "$PY" -m venv "$VENV"; } &&
  { "$VENV/bin/python" -m pip install --upgrade pip &&
    "$VENV/bin/python" -m pip install -e "$DIR"; } >"$LOG" 2>&1 || {
    echo "Installation failed. Details:" >&2; tail -n 30 "$LOG" >&2; exit 1; }
  touch "$STAMP"
  echo "Done." >&2
fi

if [ "${1:-}" = "ui" ]; then
  shift
  exec "$VENV/bin/eink-planner-ui" "$@"
fi
exec "$VENV/bin/eink-planner" "$@"
