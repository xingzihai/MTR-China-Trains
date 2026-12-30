"""HK Light Rail 1066 and 1133. Hand-traced from MTR's own side photographs.
Cab 1066 cropped at 443 527 521 587 and cab 1133 at 150 897 311 1035,
in the first embedded photograph on the respective release pages.
SVG path data preserve the footless 1, rounded 0 and open curled terminals.
"""
from pathlib import Path
from io import BytesIO
import cairosvg
from PIL import Image
paths={
'1':'M6 13L24 1H36V99H22V18L6 29Z',
'0':'M30 0C52 0 59 19 59 50S52 100 30 100S1 80 1 50S8 0 30 0ZM30 13C18 13 16 33 16 50S18 87 30 87S44 67 44 50S42 13 30 13Z',
'6':'M49 0V14C30 15 20 28 17 43C22 37 28 34 36 34C52 34 61 47 61 65C61 85 50 100 32 100C11 100 1 83 1 58C1 25 20 2 49 0ZM32 47C22 47 16 55 16 65C16 79 23 87 32 87C40 87 46 78 46 66C46 55 42 47 32 47Z',
'3':'M3 7C9 3 20 0 29 0C47 0 57 10 57 26C57 37 52 44 42 48C53 51 60 60 60 72C60 90 46 100 28 100C16 100 7 97 1 93V78C10 84 18 87 27 87C38 87 45 81 45 71C45 61 37 55 25 55H17V42H24C36 42 42 36 42 27C42 19 37 13 28 13C18 13 11 16 3 21Z'}
for num,release,positions in [('1066','23-057',[0,58,130,202]),('1133','20-075',[0,63,124,198])]:
    d=Path(__file__).parent
    url='https://www.mtr.com.hk/archive/corporate/en/press_release/PR-'+release+'-C.pdf#page=4'
    body=''.join(f'<path transform="translate({x},0)" fill="white" fill-rule="evenodd" d="{paths[n]}"/>' for n,x in zip(num,positions))
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 264 100" width="264" height="100"><desc>{url}</desc>{body}</svg>'
    (d/(num+'.svg')).write_text(svg)
    mask=Image.open(BytesIO(cairosvg.svg2png(bytestring=svg.encode(),scale=5))).getchannel('A')
    mask.resize((254,96),Image.Resampling.LANCZOS).save(d/(num+'.png'))
