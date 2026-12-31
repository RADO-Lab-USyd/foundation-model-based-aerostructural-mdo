#!/usr/bin/env bash
# Portable form of the in-container CPU launcher for the shape study.
# The controller starts the GPU worker separately and passes the case to Python.
set -e
preview=0
if [[ "${1:-}" == "--dry-run" ]]; then
    preview=1
    shift
fi
if (( $# < 2 )); then
    echo "Usage: $0 [--dry-run] CPU_LIST DRIVER.py [DRIVER_ARGS...]" >&2
    exit 2
fi
cpus="$1"
shift
if ! [[ "$cpus" =~ ^[0-9]+(-[0-9]+)?(,[0-9]+(-[0-9]+)?)*$ ]]; then
    echo "Use a CPU list such as 0-7 or 0,2,4,6,8,10,12,14." >&2
    exit 2
fi
if (( ! preview )); then
    : "${BASHRC_MDOLAB:?Set BASHRC_MDOLAB to the trusted container setup script}"
    : "${STW_WORKDIR:?Set STW_WORKDIR to the working directory inside the container}"
    # The container's environment script may read unset variables.
    source "$BASHRC_MDOLAB"
fi
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export CUDA_VISIBLE_DEVICES= OPENMDAO_REPORTS=0 PYTHONDONTWRITEBYTECODE=1
export MATCHED433_CPUS="$cpus"
export NUMBA_CACHE_DIR="${NUMBA_CACHE_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/stw/numba}"
cmd=(taskset -c "$cpus" mpirun --bind-to none -np 8 python -u "$@")
if (( preview )); then
    printf '%q ' "${cmd[@]}"
    printf '\n'
    exit 0
fi
cd -- "$STW_WORKDIR"
exec "${cmd[@]}"
