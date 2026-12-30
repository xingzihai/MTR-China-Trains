"""Changsha Maglev Express, red/white livery.

Trace the two red sweeps from the straight-on Xinhua photograph of another
unit in the fleet (CF103, 6 May 2017). Locate the badge on the dark nose of
the red car CF102A, above the red belt. The different fleet number and blue
stripe from the Xinhua reference are deliberately not transferred.

https://www.xinhuanet.com/english/2017-05/06/136261791_14940623253361n.jpg
https://upload.wikimedia.org/wikipedia/commons/f/ff/Changsha_Maglev_Express_Train.jpg
"""
# SPDX-License-Identifier: AGPL-3.0-only
from io import BytesIO
from pathlib import Path
from PIL import Image


def apply(vs,read,write):
    base='assets/mtr/cnurban/'
    obj=base+'csm_head.obj'
    sheet=base+'fleet2.png'
    lines=read(obj).decode('ascii').splitlines()
    atlas=Image.open(BytesIO(read(sheet))).convert('RGBA')
    if atlas.size!=(4096,2976):raise ValueError('Unexpected Changsha atlas size')
    # The side and the former white chin lettering share UV coordinates.
    # Cut only the two nose triangles, preserving both instances on the sides.
    points=[None]
    tex=[None]
    keep=[]
    checks=[0,0]
    for line in lines:
        if line.startswith('v '):points.append(tuple(map(float,line.split()[1:4])))
        elif line.startswith('vt '):
            u,v=map(float,line.split()[1:3])
            tex.append((round(u*4096,2),round((1-v)*2976,2)))
        elif line.startswith('g '):body=line=='g body'
        elif line.startswith('f ') and body:
            tri=[tuple(map(int,t.split('/')[:2])) for t in line.split()[1:]]
            if all(points[p][2]>7.55 for p,t in tri):
                if all(1743.9<=tex[t][0]<=2331.1 and 2853.9<=tex[t][1]<=2967.1 for p,t in tri):
                    checks[0]+=1
                    continue
                if all(3664.9<=tex[t][0]<=3871.1 and 2033.9<=tex[t][1]<=2087.1 for p,t in tri):
                    checks[1]+=1
        keep.append(line)
    if checks!=[2,8]:raise ValueError(('Unexpected Changsha front faces',checks))
    art=Image.open(Path(__file__).with_name('assets')/'csm-prow.png').convert('RGBA')
    # The original upper lettering is already tessellated to follow the nose.
    atlas.paste('#222a33',(3665,2034,3871,2087))
    badge=art.resize((160,51),Image.Resampling.LANCZOS)
    atlas.paste(badge,(3688,2035),badge)
    # Restore the neighbouring vertical pearl gradient behind the side icon.
    atlas.paste(atlas.crop((1890,2854,1892,2967)).resize((146,113)),(1744,2854))
    badge=art.resize((132,82),Image.Resampling.LANCZOS)
    atlas.paste(badge,(1752,2869),badge)
    buf=BytesIO()
    atlas.save(buf,format='PNG',compress_level=3)
    write(sheet,buf.getvalue())
    write(obj,('\n'.join(keep)+'\n').encode('ascii'))
    return 'Changsha: separate red mark under windshield, corrected side emblem'
