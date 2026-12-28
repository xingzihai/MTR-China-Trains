# SPDX-License-Identifier: AGPL-3.0-only
"""Write a 60p xmeml v5 sequence using only the Python standard library."""

from pathlib import Path
import xml.etree.ElementTree as ET


def node(parent, tag, value=None, **attributes):
    child = ET.SubElement(parent, tag, attributes)
    if value is not None:
        child.text = str(value)
    return child


def rate(parent):
    r = node(parent, 'rate')
    node(r, 'timebase', 60)
    node(r, 'ntsc', 'FALSE')


def timecode(parent):
    tc = node(parent, 'timecode')
    rate(tc)
    node(tc, 'string', '00:00:00:00')
    node(tc, 'frame', 0)
    node(tc, 'displayformat', 'NDF')


def spec(parent, audio):
    sample = node(parent, 'samplecharacteristics')
    if audio:
        node(sample, 'depth', 24)
        node(sample, 'samplerate', 48000)
    else:
        rate(sample)
        node(sample, 'width', 1920)
        node(sample, 'height', 1080)
        node(sample, 'anamorphic', 'FALSE')
        node(sample, 'pixelaspectratio', 'square')
        node(sample, 'fielddominance', 'none')


def export(root, count, clips, out, relative=False, plates=False):
    """Use local absolute URLs at import time and relative names for portable templates."""
    size = clips[-1].start + clips[-1].frames
    lengths = {}
    for c in clips:
        lengths[c.file] = max(lengths.get(c.file, 0), c.offset + c.frames)
    if plates:
        from cut import plate_lengths, timeline
        lengths.update(plate_lengths(timeline(170)))
    audio = f'sound/{count}.wav'
    lengths[audio] = size
    ids = {}

    def file(item, name):
        if name in ids:
            node(item, 'file', id=ids[name])
            return
        ids[name] = f'file-{len(ids)+1}'
        is_audio = name == audio
        source = node(item, 'file', id=ids[name])
        # Preserve logical media names even if the files are linked into the project.
        path = (root / name).absolute()
        if not path.is_file():
            raise FileNotFoundError(path)
        node(source, 'name', path.name)
        node(source, 'pathurl', name if relative else path.as_uri())
        rate(source)
        node(source, 'duration', lengths[name])
        timecode(source)
        detail = node(node(source, 'media'), 'audio' if is_audio else 'video')
        spec(detail, is_audio)
        if is_audio:
            node(detail, 'channelcount', 2)

    def add(track, number, label, name, start, offset, frames, channel=1):
        kind = 'audio' if name == audio else 'video'
        item = node(track, 'clipitem', id=f'{kind}-{number}')
        node(item, 'name', label)
        node(item, 'enabled', 'TRUE')
        node(item, 'duration', lengths[name])
        rate(item)
        node(item, 'start', start)
        node(item, 'end', start + frames)
        node(item, 'in', offset)
        node(item, 'out', offset + frames)
        file(item, name)
        source = node(item, 'sourcetrack')
        node(source, 'mediatype', kind)
        node(source, 'trackindex', channel)
        return item

    doc = ET.Element('xmeml', version='5')
    seq = node(doc, 'sequence', id='sequence-1')
    node(seq, 'name', f'MTR China Trains · 速度榜 · {count}')
    node(seq, 'duration', size)
    rate(seq)
    timecode(seq)
    media = node(seq, 'media')
    video = node(media, 'video')
    spec(node(video, 'format'), False)
    track = node(video, 'track')
    for i, c in enumerate(clips):
        source, offset = c.source(plates and bool(c.clean))
        label = f'{c.key} · {c.label}'
        if c.rank:
            label += f' · {c.speed} km/h · #{c.rank}'
        add(track, i + 1, label, source, c.start, offset, c.frames)
    stereo = node(media, 'audio')
    node(stereo, 'numOutputChannels', 2)
    spec(node(stereo, 'format'), True)
    for channel in (1, 2):
        track = node(stereo, 'track', premiereTrackType='Stereo')
        item = add(track, channel, Path(audio).name, audio, 0, 0, size, channel)
        for index in (1, 2):
            link = node(item, 'link')
            node(link, 'linkclipref', f'audio-{index}')
            node(link, 'mediatype', 'audio')
            node(link, 'trackindex', index)
            node(link, 'clipindex', 1)
            node(link, 'groupindex', 1)
        node(track, 'outputchannelindex', channel)
    ET.indent(doc, space='  ')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n'
                    + ET.tostring(doc, encoding='utf-8') + b'\n')
    print(f'{out.name}  {len(clips)} clips  {size} frames  2 audio channels')
