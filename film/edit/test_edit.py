# SPDX-License-Identifier: AGPL-3.0-only
"""Offline integrity checks. Pass --media to check files and local XML exports too."""
import argparse
from pathlib import Path
import re
import tempfile
from urllib.parse import unquote
import xml.etree.ElementTree as ET

from cut import HERE, BEAT, END, HEAD, EXTRA, check, plate_lengths, reels, timeline, verify
from timeline_xml import export


def inspect_xml(path, clips, plates=False):
    sequence = ET.parse(path).getroot().find('sequence')
    check(int(sequence.findtext('duration')) == clips[-1].start + END, 'Duration')
    video = sequence.findall('media/video/track/clipitem')
    check(len(video) == len(clips), 'XML clip count')
    paths = {f.get('id'): unquote(f.findtext('pathurl')) for f in sequence.iter('file')
             if f.findtext('pathurl')}
    for element, source in zip(video, clips):
        name, offset = source.file, source.offset
        if plates and source.clean:
            name, offset = source.clean, source.plate_in
        location = paths[element.find('file').get('id')]
        check(location == name or location.endswith('/'+name), f'Wrong source for {source.key}')
        if source.rank:
            expected_rank = f'{source.speed} km/h · #{source.rank}'
            check(element.findtext('name').endswith(expected_rank), f'Rank label for {source.key}')
        expected = (source.start, source.start+source.frames, offset, offset+source.frames)
        actual = tuple(int(element.findtext(name)) for name in ('start', 'end', 'in', 'out'))
        check(actual == expected, f'Bad XML cut at {source.key}')
    audio = sequence.findall('media/audio/track/clipitem')
    check(len(audio) == 2, 'XML stereo channels')
    for channel, item in enumerate(audio, 1):
        check(int(item.findtext('sourcetrack/trackindex')) == channel, 'XML audio routing')
        check(int(item.findtext('end')) == clips[-1].start + END, 'XML mix duration')


def run(root):
    if root:
        verify(root)
    cuts = {}
    full = timeline(170)
    speeds = [c.speed for c in full if c.speed]
    plates = plate_lengths(list(reversed(full)))
    check(plates == plate_lengths(full), 'Clean lookup must ignore program order')
    for n in (170, 64):
        clips = timeline(n)
        plates = plate_lengths(clips)
        cuts[n] = {clip.key for clip in clips[1:-2]}
        for c in clips[1:-2]:
            check(c.rank == 1 + sum(v > c.speed for v in speeds), f'Global rank for {c.key}')
            if c.clean:
                check(c.source(True) == (c.clean, c.plate_in), f'Wrong plate for {c.key}')
                check(c.plate_in + BEAT <= plates[c.clean], f'Plate overrun for {c.key}')
        total = HEAD + n*BEAT + EXTRA + END
        check(sum(frames for _, frames in reels(clips)) == total, 'Frame total')
        metadata = (HERE / f'{n}.ffmetadata').read_text(encoding='utf-8')
        segments = re.findall(r'TIMEBASE=1/60\nSTART=(\d+)\nEND=(\d+)\ntitle=.+', metadata)
        position = 0
        for lo, hi in segments:
            check(int(lo) == position and int(hi) > position, 'Chapter alignment')
            position = int(hi)
        check(position == total, 'Chapter duration')
        inspect_xml(HERE / f'MTR-China-Trains-{n}.xml', clips)
        if root:
            with tempfile.TemporaryDirectory() as d:
                p = Path(d) / f'{n}.xml'
                export(root, n, clips, p)
                inspect_xml(p, clips)
                export(root, n, clips, p, plates=True)
                inspect_xml(p, clips, plates=True)
            template = root / f'MTR-China-Trains-{n}.xml'
            if template.is_file() and template.resolve().parent != HERE:
                inspect_xml(template, clips)
        print(f'{n} ranked trains, {len(segments)} chapters, {total} frames OK')
    check(cuts[64].issubset(cuts[170]), 'Unknown vehicle in the shorter edition')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--media', type=Path)
    run(parser.parse_args().media)
