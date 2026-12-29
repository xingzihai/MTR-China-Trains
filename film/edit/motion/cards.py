# SPDX-License-Identifier: AGPL-3.0-only
"""Composite name, speed and rank graphics on the 41 full-length tracking shots."""
import argparse
import csv
import subprocess as sp
import sys
from pathlib import Path

import numpy as np

edit = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(edit))
from badges import patches, apply
from cut import probe
from typography import wordmark, basis

encode='ffmpeg -nostdin -v error -y -threads 1 -f rawvideo -s 1920x1080 -pix_fmt yuv420p -r 60 -i - -an -c:v libx264 -preset veryfast -threads 3 -x264-params scenecut=0 -g 24 -keyint_min 24 -crf 11 -maxrate 64M -bufsize 72M -profile:v high -level:v 4.2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -pix_fmt yuv420p -video_track_timescale 60000'.split()

def namecard(c, row):
    key = row['key']
    c.names[key] = wordmark(key, row['label']), row['model']
    if int(c.ledger[key][5]) != int(row['speed_kmh']) or c.travel[key][4] != row['stop']:
        raise ValueError(f'Incompatible location or speed for {key}')
    c.ledger[key][6] = basis(row['speed_type'])
    station = c.station
    try:
        # This station is already identified by the illuminated canopy sign.
        if key == 'tp301':
            c.station = lambda ver, key: c.Image.new('RGBA', (434, 86))
        return c.namecard('all', int(row['beat']) - 1)
    finally:
        c.station = station


def write(c, row, source, path):
    badge = namecard(c, row)
    masks = list(patches(row, 170))
    cmd = ('ffmpeg -nostdin -v error -filter_threads 1 -filter_complex_threads 1 '
           '-threads 2 -i').split() + [source] + (
           '-f rawvideo -pix_fmt rgba -video_size 1920x1080 -framerate 5/2 -i pipe:0 '
           '-filter_complex [0:v][1:v]overlay=0:0:format=yuv420:alpha=straight:repeatlast=1[out] '
           '-map [out] -frames:v 24 -f rawvideo -pix_fmt yuv420p -').split()
    with sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.PIPE) as dec, \
         sp.Popen(encode + [path], stdin=sp.PIPE) as enc:
        dec.stdin.write(badge)
        dec.stdin.close()
        frame = np.empty((1620, 1920), dtype='u1')
        for i in range(24):
            if dec.stdout.readinto(frame) != frame.nbytes:
                raise ValueError(f'Incomplete frame {i} in {source}')
            planes = [frame[:1080], frame[1080:1350].reshape(540,960), frame[1350:].reshape(540,960)]
            apply(planes, masks)
            enc.stdin.write(memoryview(frame))
        enc.stdin.close()
        for proc in (dec, enc):
            if proc.wait():
                raise sp.CalledProcessError(proc.returncode, proc.args)
    probe(path, 24)
    print(path, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--media', type=Path, default=edit, help='Extracted Edit.zip directory')
    parser.add_argument('output', type=Path)
    parser.add_argument('keys', nargs='*', help='Shot IDs, default all 41')
    args = parser.parse_args()
    folder = args.output.resolve()
    media = args.media.resolve()
    for root in (edit, media):
        if any(folder.is_relative_to((root / d).resolve()) for d in ('plates', 'video', 'sound')):
            parser.error('Choose an output folder outside the input media folders.')
    with (edit / '170.tsv').open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    subset = {r['key']: r for r in rows if r['plate'] == r['key']}
    keys = args.keys or subset
    for key in keys:
        if key not in subset:
            parser.error(f'{key} is not one of the 41 tracking shots.')
        if not (media / 'plates' / (key+'.mp4')).is_file():
            parser.error(f'Missing {key}.mp4. Point --media to the extracted Edit.zip directory.')
    project = Path('Promo/Prism/Island/source').resolve()
    if not (project / 'schedule.py').is_file():
        parser.error('Run from the MTR-China-Trains repository root.')
    sys.path.insert(0, str(project))
    import compose as c
    c.fleet['all'] = [r['key'] for r in rows]
    folder.mkdir(exist_ok=True, parents=True)
    for key in keys:
        filename = key + '.mp4'
        write(c, subset[key], media / 'plates' / filename, folder / filename)


if __name__ == '__main__':
    main()
