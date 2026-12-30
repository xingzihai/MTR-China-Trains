"""Hard-seat type lettering on the side of the 25B coach.

Hand-traced from the five glyphs in r6/25b-24.jpg, using the crop
(x=1020, y=1458, width=200, height=94) of the original image.
Reference https://commons.wikimedia.org/wiki/File:YZ25B_343771@BJX_(20150105122945).JPG
The sloping baseline was straightened. No photo pixels or coach number
are included. The small designation shares the baseline of YZ.
"""
from io import BytesIO

import cairosvg
from PIL import Image, ImageColor


# Coordinate units correspond to the photographed strokes after straightening.
_Y = "M0 0 H11.8 L23.1 23.2 L34.4 0 H46.1 L28.6 36.3 V62 H17.5 V36.3 Z"
_Z = "M58 0 H102.8 V9.5 L73.2 51.6 H103 V62 H57.2 V52.6 L86.9 10.5 H58 Z"
_TWO = """
M111.6 44.9 C111.9 39.3 115 36 120.5 36
C125.7 36 129 39.2 129 43.8
C129 47.8 126.6 50.2 122.5 53.8
L118.6 57.3 H129.3 V62 H111.5
C111.6 57.8 113.4 55.1 118.4 50.7
C122.8 46.9 123.8 45.6 123.8 43.6
C123.8 41.7 122.6 40.5 120.4 40.5
C118.2 40.5 116.9 42.1 116.8 44.9 Z"""
_FIVE = """
M140.4 36 H154.2 V40.6 H144.4 L143.7 45.6
C144.9 44.5 146.3 44 148.2 44
C152.7 44 156 47.4 156 52.6
C156 58.3 152.5 62 146.8 62
C141.9 62 138.5 59.4 138 54.7
L143 54.2 C143.4 56.3 144.8 57.7 146.9 57.7
C149.3 57.7 150.7 55.8 150.7 52.9
C150.7 49.9 149.1 48.1 146.8 48.1
C145.1 48.1 144 48.9 143 50.1 L138.5 49.5 Z"""
_B = """
M164 36 H173.2 C178.6 36 181.1 38.4 181.1 42.5
C181.1 45.1 180.1 47 177.8 48.1
C180.5 48.8 182 51 182 54
C182 59.3 178.9 62 173.4 62 H164 Z
M169.1 40.3 V46.1 H173
C175.1 46.1 176.1 45 176.1 43.1
C176.1 41.3 175.1 40.3 173 40.3 Z
M169.1 50.3 V57.5 H173.3
C175.8 57.5 176.9 56.1 176.9 53.8
C176.9 51.5 175.6 50.3 173.2 50.3 Z"""


def draw(ink='#f8f5e4', height=240):
    """Return a tight, transparent RGBA image of the YZ25B designation."""
    paths = f'<path fill-rule="evenodd" d="{_Y} {_Z} {_TWO} {_FIVE} {_B}"/>'
    return _render(paths, 182, 62, ink, height)


def _render(paths, w, h, ink, height):
    if not isinstance(height, int) or height < 1:
        raise ValueError('height must be a positive integer')
    width = round(height * w / h)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"
                  preserveAspectRatio="none">{paths}</svg>"""
    scale = 4 if height <= 512 else 1
    data = cairosvg.svg2png(bytestring=svg.encode(), output_width=width*scale,
                             output_height=height*scale)
    with Image.open(BytesIO(data)) as img:
        mask = img.getchannel('A').resize((width, height), Image.Resampling.LANCZOS)
    color = ImageColor.getcolor(ink, 'RGBA') if isinstance(ink, str) else tuple(ink)
    result = Image.new('RGBA', mask.size, color)
    if len(color) == 4 and color[3] < 255:
        mask = mask.point(lambda x: round(x * color[3] / 255))
    result.putalpha(mask)
    return result.crop(mask.getbbox())

# The second inscription was measured separately on the same photograph,
# at (1570, 1402) with a 178 x 106 crop. The two lines are centred.
# Hard-seat characters are drawn stroke by stroke to keep the flared terminals.
_YING = """
M23 2.6H33L35 0.3L37 3.2L36.4 4.6H23.4Z
M28.5 4H33Q31.3 15 28.6 20Q26.3 25 22.8 29L22.1 27Q26.8 17 28.5 4Z
M26.1 16L29 17.2V42L25.9 43.3Z
M28 17H32.1L33.7 15L36.7 18L35.8 19.6V38L32.5 39V19.5H28Z
M28.5 34.4H33.5V37H28.5Z
M36.3 2.4H51.8L54.4 0L57.7 3.6L57.2 4.9H36.5Z
M37.4 8.2L41.1 10H52L53.4 8L57.5 11.3L56.1 12.8V29.8L52.4 31V12.5H41V30.1L37.4 31.3Z
M39.4 18H53.9V20.5H39.4Z
M39.7 26H54.3V28.5H39.7Z
M44.5 4.1H48.6V26Q48.5 36.5 44 41Q40.8 45.4 33.1 48L32.5 46.8Q40 42.2 42.3 37Q44.5 32 44.5 24Z
M39.6 30.1Q46.6 40.4 59.3 42.1L59.1 43.3Q56.6 43.9 55.2 46.7Q44.4 42.5 38.3 31Z"""
_ZUO = """
M79.3 0Q86.8 1.5 86.4 5.2Q85.7 8.2 82.5 7L79 1Z
M69.3 4.8L73.5 6.7H93.3L96 3.8L99.1 7.7L98.6 9.2H73.6V21.5Q73.6 40.1 66.2 48L65.4 47Q69.7 36 69.3 22Z
M82.9 10.2L88.1 11.4L86.9 13V44H82.9Z
M76.7 11.3L81.7 13.1L80.3 14.6Q79.8 16.7 79.4 18.2Q83.5 21.4 83.4 25.4Q82.7 28.1 80.8 27L78.5 21Q76.9 25.8 73.1 29.8L72.5 28Q75.9 20.4 76.7 11.3Z
M90.9 11.4L95.9 13.2L94.6 14.9L93.4 18.9Q99.9 22.9 98.5 27.5Q97.1 30.3 95.4 27.6Q94.7 23.9 92.4 21.5Q90.4 26.6 87.4 29.1L86.5 28.4Q89.7 21.6 90.9 11.4Z
M74.1 31.9H90.9L93.4 29L96.7 33L96.3 34.6H74.5Z
M70.2 43.2H94L96.7 40L100.5 44.4L99.8 46H70.4Z"""
_CHE = """
M106.4 8H131.4L134.1 4.9L137.6 9L136.9 10.6H106.8Z
M117.1 0L122.8 2.1L121.4 3.7Q118.3 14.1 115.3 21.5H129.5L131.8 18.8L135.1 22.9L134.4 24.3H114.4L112.3 25.9L109.5 21.8Q111.4 21.1 112.2 18.3Q115.2 10.7 117.1 0Z
M120.1 12.8L125.9 14.2L124.5 15.9V46.6L120.1 48Z
M104.5 32.9H132.2L135.1 29.6L138.9 34.2L138.2 35.7H105Z"""

# Ten individually positioned capitals, with the counters cut out of O.
_ROMAN = """
M0 55H4.5L7.9 62.9L11.4 55H15.8L9.9 66.9V74.5H5.8V66.9Z
M19 55H23V74.5H19Z
M26.7 55H30.8L36.8 66.7V55H40.3V74.5H36.3L30.2 62.7V74.5H26.7Z
M58.7 60.4L54.9 61Q54.1 58.4 51.4 58.4Q47.7 58.4 47.7 64.8Q47.7 71.1 51.8 71.1Q53.7 71.1 55.1 69.9V67.1H51.5V63.8H58.9V72Q55.2 74.5 51.6 74.5Q43.7 74.5 43.7 64.8Q43.7 55 51.6 55Q57.2 55 58.7 60.4Z
M62 55H75.8V58.4L66.9 71H76V74.5H61.7V71.2L70.6 58.5H62Z
M79.5 55H83.5V67.4Q83.5 71 86.6 71Q89.8 71 89.8 67.4V55H93.8V67.5Q93.8 74.5 86.6 74.5Q79.5 74.5 79.5 67.5Z
M104.4 55Q112 55 112 64.8Q112 74.5 104.4 74.5Q96.8 74.5 96.8 64.8Q96.8 55 104.4 55Z
M104.4 58.5Q100.8 58.5 100.8 64.8Q100.8 71 104.4 71Q108 71 108 64.8Q108 58.5 104.4 58.5Z
M128.7 61L124.8 61.8Q124.2 58.5 121.7 58.5Q118.2 58.5 118.2 64.8Q118.2 71 121.6 71Q124.1 71 125 67.2L128.8 68.2Q127.2 74.5 121.6 74.5Q114.2 74.5 114.2 64.8Q114.2 55 121.7 55Q127.3 55 128.7 61Z
M131.4 55H135.3V62.4H141V55H144.9V74.5H141V66H135.3V74.5H131.4Z
M147.8 55H159.6V58.5H151.7V62.6H159V66.1H151.7V71H160V74.5H147.8Z"""


def kind(ink='#f8f5e4', height=220):
    """Return the two tightly cropped lines 硬座车 and YINGZUOCHE."""
    han = ''.join(f'<path d="{p}"/>' for group in (_YING, _ZUO, _CHE)
                  for p in group.splitlines() if p.strip())
    return _render(han + f'<path fill-rule="evenodd" d="{_ROMAN}"/>',
                   160, 74.5, ink, height)
