# SPDX-License-Identifier: AGPL-3.0-only
"""Lettering on the X70 / NX70 solebar and the YZ25T hard-seat coach.

Hand paths follow the white stencil bridges under the containers in
https://commons.wikimedia.org/wiki/File:20230324_CRCT_containers_on_X70_5249278_on_Jingguang_Railway.jpg
https://commons.wikimedia.org/wiki/File:NX70_5462717@SRP_(20231204093715).jpg
For YZ25T cross-check both ends of the blue coach, and the less oblique
second coach for the stroke width of the subscript.
https://commons.wikimedia.org/wiki/File:YZ25T_350943@BJX_(20150118140607).JPG
https://commons.wikimedia.org/wiki/File:YZ25T_350938@BJX_(20150319164116).JPG
"""
import io
import cairosvg
from PIL import Image

# Coordinates relative to a 100-unit height. Keep the cuts in the X,
# disconnected cap of 7 and the four bridges of 0.
_SEVEN = """M0 41H38L33 51H0Z M23 55H34Q20 77 18 100H7Q9 78 23 55Z"""
_ZERO = """M18 41C6 43 1 53 0 68H10Q11 55 18 51Z
M22 41C34 43 39 53 40 68H30Q29 55 22 51Z
M18 100C6 98 1 88 0 73H10Q11 86 18 90Z
M22 100C34 98 39 88 40 73H30Q29 86 22 90Z"""
_N = """M0 0H13V100H0Z M52 0H65V100H52Z M17 2L48 68V98L17 33Z"""
_X = """M0 0H17L29 29L21 46Z M49 0H65L17 100H0Z M45 54L65 100H48L36 72Z"""
# T-series hard-seat car whose letters are narrower than the B series.
_YZ = """M0 0H15L32 42L49 0H64L39 58V100H25V58Z
M75 0H132V13L89 86H132V100H73V87L116 13H75Z"""
_T = """M0 72Q1 58 14 58Q28 58 28 70Q28 77 18 85L10 93H28V100H0V94L14 81Q22 74 20 69Q19 65 14 65Q8 65 8 72Z
M37 59H62V66H44L43 75Q47 72 51 72Q63 72 63 85Q63 100 50 100Q36 100 35 88H43Q44 93 50 93Q56 93 56 85Q56 78 50 78Q46 78 43 81H36Z
M69 59H99V66H88V100H80V66H69Z"""


def draw(key,ink,height):
    if key=='25t':
        parts=[(0,_YZ),(142,_T)]
        width=241
    else:
        x=79 if key=='nx70' else 0
        parts=([(0,_N)] if x else [])+[(x,_X),(x+73,_SEVEN),(x+118,_ZERO)]
        width=x+158
    body=''.join(f'<path transform="translate({x} 0)" d="{path}"/>' for x,path in parts)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 100"><g fill="{ink}">{body}</g></svg>'
    raw=cairosvg.svg2png(bytestring=svg.encode(),output_width=width*6,output_height=600)
    art=Image.open(io.BytesIO(raw)).convert('RGBA')
    return art.resize((round(width*height/100),height),Image.Resampling.LANCZOS)
