#!/usr/bin/env bash
# Reproduce the public calculations with the active Python environment.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
python_cmd="${PYTHON:-python}"
"$python_cmd" study.py
"$python_cmd" wing_demo.py
"$python_cmd" plot_limits.py local/limits.png
printf 'Saved local/limits.png\n'
