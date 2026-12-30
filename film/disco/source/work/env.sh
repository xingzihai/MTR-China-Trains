#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export MTR_ROOT="$here/render" UHD="$here/render/uhd-work"
export MTR_SKY="$MTR_ROOT/MTR-China-Trains/Promo/Velocity/source/sky.png"
export PYTHONPATH="$here/lib${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export EGL_PLATFORM=surfaceless
export LIBVA_DRIVER_NAME=iHD
export LP_NUM_THREADS=2
export MTR_MODEL='v1.4.0 Emblems'
export OMP_THREAD_LIMIT=4
export RAYON_NUM_THREADS=2

export MTR_SPP=8 OMP_WAIT_POLICY=PASSIVE
export PYTHONPATH="$MTR_ROOT/retime_lib:$PYTHONPATH"
export MTR_MIX="$MTR_ROOT/input/完整版混音.wav" MTR_CHAPTERS="$UHD/新版章节.ffmetadata"
export OMP_NUM_THREADS=3
export TMPDIR="$here/temp" MESA_SHADER_CACHE_DIR="$here/temp"
export MTR_SHARED_READY=1
