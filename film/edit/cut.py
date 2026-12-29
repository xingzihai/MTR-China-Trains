#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Assemble both 60p edits, trim to single beats and export NLE timelines."""

import argparse
from collections import defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
import hashlib
from itertools import groupby
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import wave


HERE = Path(__file__).resolve().parent
FPS, BEAT, HEAD, EXTRA, END = 60, 24, 96, 96, 384
BRAND = 'powered by xingzihai | https://github.com/xingzihai/MTR-China-Trains'


def check(ok, problem):
    if not ok:
        raise ValueError(problem)


@dataclass(frozen=True)
class Clip:
    key: str
    label: str
    file: str
    start: int
    offset: int
    frames: int
    clean: str = ''
    plate_in: int = 0
    speed: int = 0
    rank: int = 0

    def source(self, clean=False):
        """Resolve the actual input and frame offset for either editorial layer."""
        if clean:
            check(self.clean, f'No uncaptioned plate for {self.key}')
            return self.clean, self.plate_in
        return self.file, self.offset


def plate_lengths(clips):
    """Check each original plate in camera order, independently of the speed order."""
    positions = defaultdict(list)
    for c in clips:
        if c.clean:
            positions[c.clean].append(c.plate_in)
    lengths = {}
    for name, offsets in positions.items():
        size = len(offsets) * BEAT
        check(sorted(offsets) == list(range(0, size, BEAT)),
              f'Duplicate or missing camera cuts in {name}')
        lengths[name] = size
    check(sum(lengths.values()) == (45 if len(clips)==173 else 16) * BEAT, 'Incomplete clean plate map')
    return lengths


PLATE_KEYS = {
    64: {
        'harbor': 'khlrt dhlrt tpbr tpyel',
        'city': 'tp301 tp381 khred tcgreen tyloc tyexp',
        'coast': 'emu800 emu900 temu1000 temu2000 emu3000 tw700t',
    },
    170: {
        'khlrt': 'khlrt',
        'dhlrt': 'dhlrt',
        'tcgreen': 'tcgreen',
        'tpbr': 'tpbr',
        'tp301': 'tp301',
        'tpyel': 'tpyel',
        'tp381': 'tp381',
        'khred': 'khred',
        'tyloc': 'tyloc',
        'ss4g': 'ss4g',
        'sh11': 'sh11',
        'tyexp': 'tyexp',
        'bj19': 'bj19',
        'c70': 'c70',
        'hxd3': 'hxd3',
        '25b': '25b',
        'hxd3c': 'hxd3c',
        'sz11': 'sz11',
        'hxd2': 'hxd2',
        'hxd1': 'hxd1',
        '25g': '25g',
        'gq70': 'gq70',
        'p70': 'p70',
        'hxd1c': 'hxd1c',
        'emu800': 'emu800',
        'gz3': 'gz3',
        'emu900': 'emu900',
        'dg2': 'dg2',
        'temu1000': 'temu1000',
        'wzs1': 'wzs1',
        'temu2000': 'temu2000',
        'hz19': 'hz19',
        'emu3000': 'emu3000',
        '25k': '25k',
        'cd18': 'cd18',
        'df4d': 'df4d',
        'hxd1d': 'hxd1d',
        'df11': 'df11',
        'df11g': 'df11g',
        'crh6a': 'crh6a',
        'crh1a': 'crh1a',
        'race170': 'cr300bf crh5a crh2e tw700t',
    },
}


def check_speed_order(clips, full):
    """Scores are relative to the same 170 cars, even for the shorter edition."""
    entries = clips[1:-2]
    by_id = {c.key: c for c in full[1:-2]}
    check(len(by_id) == 170, 'The full speed table must contain 170 unique vehicles')
    # A continuous tracking shot with a 300 km/h insert, without changing the chart.
    speeds_in_cut = [c.speed for c in entries]
    expected = sorted(speeds_in_cut)
    if len(entries) == 170:
        expected[124:133] = [130, 120] * 4 + [130]
    expected.insert(expected.index(250) + (3 if len(entries)==170 else 0), expected.pop(expected.index(300)))
    check(speeds_in_cut == expected, 'Check the order at the start of the parallel run')
    duel = {170: 'cr300bf crh5a crh2e tw700t cr300af crh2eng crh2g crh2a crh380cl crh380a crh3c crh380d crh380b cr400afa cr400bfb cr400afz cr400bfa cr400afb cr400bfc cr400bf cr400af',
            64: 'tw700t crh2a cr300bf crh5a cr300af crh380a crh380d crh3c crh380b cr400afz cr400bfc cr400bf cr400af'}
    check([c.key for c in entries if c.speed >= 250] ==
          [*duel[len(entries)].split(), 'smt'], 'The parallel run must be uninterrupted')
    speeds = [c.speed for c in by_id.values()]
    ranks = {v: 1 + sum(s > v for s in speeds) for v in set(speeds)}
    for c in entries:
        ref = by_id.get(c.key)
        check(ref and c.speed > 0 and c.speed == ref.speed, f'Check speed for {c.key}')
        check(c.rank == ref.rank == ranks[c.speed], f'Check shared rank for {c.key}')
        mapping = PLATE_KEYS[len(entries)]
        expected_plate = next(((f'plates/{name}.mp4', j * BEAT)
                               for name, keys in mapping.items()
                               for j, key in enumerate(keys.split()) if c.key == key), ('', 0))
        check((c.clean, c.plate_in) == expected_plate, f'Check plate for {c.key}')


def timeline(n):
    """Map each cut to a source range and a record range, both half open."""
    with (HERE / f'{n}.tsv').open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    check(len(rows) == len({r['key'] for r in rows}) == n, 'Check table length and IDs')
    clips = [Clip('intro', '片头', 'video/intro.mp4', 0, 0, HEAD)]
    for index, row in enumerate(rows):
        reel = row['reel']
        check(re.fullmatch(r'[a-z0-9_-]+', reel), 'Invalid reel')
        check(re.fullmatch(r'[A-Za-z0-9_-]+', row['key']), 'Invalid vehicle ID')
        start = HEAD + index * BEAT
        offset = int(row['reel_in'])
        check(int(row['beat']) == index + 1 and int(row['start_frame']) == start,
              f'Check timeline at beat {index + 1}')
        check(offset >= 0 and offset % BEAT == 0, 'Bad reel offset')
        check(row['clean'] in {'0', '1'}, 'Bad clean flag')
        clean, plate_in = '', 0
        if row['clean'] == '1':
            check(re.fullmatch(r'[a-z0-9_-]+', row['plate']), 'Invalid plate name')
            clean = f"plates/{row['plate']}.mp4"
            plate_in = int(row['plate_in'])
            check(plate_in >= 0 and plate_in % BEAT == 0, 'Bad plate offset')
        clips.append(Clip(row['key'], row['label'], f'video/{n}-{reel}.mp4',
                          start, offset, BEAT, clean, plate_in, int(row['speed_kmh']),
                          int(row['rank'])))
    last = clips[-1]
    check(last.key == 'smt', 'The closing shot must connect to the fly-by')
    clips.append(Clip('flyby', '磁浮延时', last.file, last.start + BEAT, last.offset + BEAT, EXTRA))
    clips.append(Clip('table', '沙盘点灯', 'video/table.mp4', HEAD + BEAT*n + EXTRA, 0, END))
    check_speed_order(clips, clips if n == 170 else timeline(170))
    plate_lengths(clips)
    return clips


def reels(clips):
    """For stream-copy mode, each source reel must play in full, in order."""
    for name, group in groupby(clips, key=lambda c: c.file):
        pos = 0
        for clip in group:
            check(clip.offset == pos, f'Nonconsecutive cuts in {name}. Use remix or xml.')
            pos += clip.frames
        yield name, pos


def probe(path, frames, mixed=False):
    info = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', path]))
    streams = info['streams']
    video = [s for s in streams if s['codec_type'] == 'video']
    check(len(video) == 1 and (mixed or len(streams) == 1), f'Check streams in {path}')
    v = video[0]
    check((v['width'], v['height'], v['codec_name'], v['pix_fmt'], v['color_space'],
           Fraction(v['avg_frame_rate']), int(v['nb_frames']), v['time_base'])
          == (1920, 1080, 'h264', 'yuv420p', 'bt709', FPS, frames, '1/60000'),
          f'Video format or length mismatch in {path}')
    if mixed:
        audio = [s for s in streams if s['codec_type'] == 'audio']
        check(len(audio) == 1, f'Check audio count in {path}')
        a = audio[0]
        check(a['codec_name'] == 'aac' and int(a['sample_rate']) == 48000
              and a['channels'] == 2 and int(a['duration_ts']) == 800 * frames
              and Fraction(a['start_time']) == Fraction(v['start_time']) == 0,
              f'Audio timing mismatch in {path}')


def verify(root):
    for line in (HERE / 'MEDIA.sha256').read_text(encoding='ascii').splitlines():
        expected, name = line.split('  ', 1)
        check(re.fullmatch(r'(video|sound|plates)/[a-z0-9_-]+\.(mp4|wav)', name), 'Bad media name')
        digest = hashlib.sha256()
        with (root / name).open('rb') as f:
            for chunk in iter(lambda: f.read(1 << 20), b''):
                digest.update(chunk)
        check(digest.hexdigest() == expected, f'SHA-256 mismatch in {name}')
    for n in (170, 64):
        clips = timeline(n)
        for name, duration in reels(clips):
            probe(root / name, duration)
        for name, frames in plate_lengths(clips).items():
            probe(root / name, frames)
        with wave.open(str(root / 'sound' / f'{n}.wav')) as f:
            check((f.getframerate(), f.getnchannels(), f.getsampwidth(), f.getnframes())
                  == (48000, 2, 3, (clips[-1].start + END) * 800), 'Check WAV length')
    print('All media SHA-256 values, video formats and WAV lengths OK.')


def encode(out, frames, command, mixed, data=None):
    """Only replace a previous export after a successful probe."""
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        tmp = Path(folder) / 'output.mp4'
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', *command,
                        '-metadata', 'artist=xingzihai', '-metadata', 'comment='+BRAND,
                        '-movflags', '+faststart', '-video_track_timescale', '60000', tmp],
                       input=data, check=True)
        probe(tmp, frames, mixed)
        tmp.replace(out)
    print(f'{out.name}  {frames} frames  {frames / FPS:.1f} s  {out.stat().st_size} bytes')


def build(root, n, clips, out):
    listing = ['ffconcat version 1.0']
    for name, duration in reels(clips):
        # The concat manifest contains only locally resolved, quoted paths.
        path = (root / name).resolve(strict=True).as_posix()
        check('\n' not in path and '\r' not in path, 'Invalid line break in media path')
        quoted = path.replace("'", "'\\''")
        listing.extend([f"file 'file:{quoted}'", f'duration {duration/FPS:.6f}'])
    encode(out, clips[-1].start + END, [
        '-f', 'concat', '-safe', '0', '-protocol_whitelist', 'pipe,file', '-i', 'pipe:0',
        '-i', root / f'sound/{n}.wav', '-i', HERE / f'{n}.ffmetadata',
        '-map', '0:v:0', '-map', '1:a:0', '-map_chapters', '2',
        '-c:v', 'copy', '-c:a', 'aac', '-ar', '48000', '-b:a', '320k',
        '-metadata', f'title=轨变 · 万象 / {n} 款 · 双线竞速 · 音乐与音效'
    ], True, ('\n'.join(listing)+'\n').encode('utf-8'))


def remix(root, clips, keys, clean, out):
    """Use exact input frames even for cuts between keyframes."""
    by_key = {clip.key: clip for clip in clips[1:-2]}
    check(1 <= len(keys) <= 32, 'Choose 1 to 32 beats for remix. Use xml for longer edits.')
    command = ['-filter_complex_threads', '2']
    filters = []
    for i, key in enumerate(keys):
        check(key in by_key, f'Unknown vehicle {key}')
        c = by_key[key]
        name, offset = c.source(clean)
        command += ['-threads', '2', '-ss', f'{offset / FPS:.1f}', '-t', '0.4', '-i', root / name]
        filters.append(f'[{i}:v]trim=end_frame={BEAT},'
                       f'settb=1/{FPS},setpts=N[v{i}]')
    inputs = ''.join(f'[v{i}]' for i in range(len(keys)))
    filters.append(inputs+f'concat=n={len(keys)}:v=1:a=0[cut]')
    command += ['-filter_complex', ';'.join(filters), '-map', '[cut]', '-an',
                '-c:v', 'libx264', '-threads', '4', '-crf', '12', '-preset', 'fast',
                '-g', str(BEAT), '-sc_threshold', '0', '-r', str(FPS), '-pix_fmt', 'yuv420p',
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
    encode(out, len(keys)*BEAT, command, False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--media', type=Path, default=HERE, help='Extracted media root')
    sub = parser.add_subparsers(dest='action', required=True)
    sub.add_parser('check', help='Verify both editions against the media manifest')
    for name in ('build', 'remix', 'xml'):
        p = sub.add_parser(name)
        p.add_argument('count', type=int, choices=[170, 64])
        p.add_argument('-o', '--output', type=Path)
        if name == 'remix':
            p.add_argument('keys', nargs='+')
            p.add_argument('--clean', action='store_true', help='Require plates without graphics')
        if name == 'xml':
            p.add_argument('--plates', action='store_true', help='Use clean plates wherever available')
    args = parser.parse_args()
    root = args.media.resolve()
    if args.action == 'check':
        verify(root)
        return
    n = args.count
    clips = timeline(n)
    if args.action == 'build':
        out = args.output or Path(f'MTR-China-Trains-{n}-Music.mp4')
    elif args.action == 'remix':
        out = args.output or Path('remix.mp4')
    else:
        out = args.output or Path(f'MTR-China-Trains-{n}.xml')
    out = out.resolve()
    check(out.suffix.lower() == ('.xml' if args.action == 'xml' else '.mp4'), 'Wrong file extension')
    for d in ('video', 'plates', 'sound'):
        check(not out.is_relative_to(root / d), 'Choose a separate export directory')
    if args.action == 'build':
        build(root, n, clips, out)
    elif args.action == 'remix':
        remix(root, clips, args.keys, args.clean, out)
    else:
        from timeline_xml import export
        export(root, n, clips, out, plates=args.plates)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
