#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export MTR_ROOT="$here/render" UHD="$here/render/uhd-work"
export MTR_MASTER="$MTR_ROOT/input/audio-source.mp4"
export MTR_SKY="$MTR_ROOT/MTR-China-Trains/Promo/Velocity/source/sky.png"
export PYTHONPATH="$here/lib${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export EGL_PLATFORM=surfaceless
export LIBVA_DRIVER_NAME=iHD
export LP_NUM_THREADS=2
export MTR_CPUS=0-15
export MTR_MODEL='v1.4.0 Emblems'
export OMP_THREAD_LIMIT=4
export RAYON_NUM_THREADS=2

export MTR_SPP=8 OMP_WAIT_POLICY=PASSIVE
