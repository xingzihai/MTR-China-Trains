#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Rebuild the P2 sound mix from a local master, or just the original train effects."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import wave

HERE = Path(__file__).resolve().parent
MASTER_SHA256 = '05fdfe705964b19a1f84a9906c279920142acf95e387694c0be522432e5b8565'
PCM_SHA256 = 'a9e350b45f2f036f83d99e7b252044022ce63a0f666c67de1be3b1704de1dcb8'


def run(script, *args):
    env = os.environ.copy()
    for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
        env[name] = '1'
    subprocess.run([sys.executable, '-B', HERE / script, *args], env=env, check=True)


def verify(path):
    with wave.open(str(path), 'rb') as wav:
        if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(), wav.getnframes()) != (48000, 2, 3, 5603200):
            raise ValueError('Expected 48 kHz stereo PCM24 with 5,603,200 samples per channel')
        digest = hashlib.sha256(wav.readframes(wav.getnframes())).hexdigest()
    if digest != PCM_SHA256:
        raise ValueError(f'PCM SHA-256 differs from P2 ({digest}). Check the input, dependencies and FFmpeg version.')
    print('P2 PCM SHA-256 verified:', digest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--input', type=Path, help='Local M4A master for the P2 edit')
    mode.add_argument('--foley-only', action='store_true', help='Make effects without music')
    mode.add_argument('--verify', type=Path, help='Verify an existing 24-bit mix.wav')
    parser.add_argument('--out', type=Path, help='A fresh work directory')
    parser.add_argument('--timeline', type=Path, default=HERE.parent / 'source/work/render/uhd-work')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Please enable Python assertions')
    if args.verify:
        verify(args.verify)
        return
    if not args.out:
        parser.error('--out is required for a rebuild')
    if args.input:
        if not args.input.is_file() or hashlib.sha256(args.input.read_bytes()).hexdigest() != MASTER_SHA256:
            parser.error('Supply the matching local M4A described in README.md, or use --foley-only.')
    for path in [args.timeline/'逐拍剪辑表.tsv',
                 args.timeline/'节拍帧.json', args.timeline/'变速锚点.json']:
        if not path.is_file():
            parser.error(f'Missing {path}. Supply the correct --timeline directory.')
    out = args.out.resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error('Choose a new or empty output directory')
    run('cues.py', '--timeline', args.timeline.resolve(), '--out', out/'foley')
    stats = json.loads((out/'foley/校验.json').read_text(encoding='utf-8'))
    if (stats['frames'], stats['samples'], stats['events']) != (7004, 5603200, 197):
        raise ValueError('Unexpected P2 effect count or duration')
    if args.foley_only:
        return
    run('polish.py', args.timeline.resolve(), args.input.resolve(), out)
    run('qc.py', out)
    verify(out/'mix.wav')


if __name__ == '__main__':
    main()
