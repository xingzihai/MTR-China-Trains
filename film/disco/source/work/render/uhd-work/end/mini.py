# SPDX-License-Identifier: AGPL-3.0-only
"""Install miniature consists from the current Fine/Urban models in both atlas and table."""
from pathlib import Path

def install(s):
    rows=Path(__file__).with_name('miniature.inc').read_text()
    s=s[:s.index('def mini(col):')]+rows+'\n'+s[s.index('traffic=['):]
    s=s.replace('   place(sets[sid],*vec,fwd[0],fwd[2])','''   micro=sets[sid]
   micro[0].use(0)
   place(micro[1 if j==0 else 3 if j==count-1 else 2],*vec,fwd[0],fwd[2])
 img.use(0)''')
    assert 'sets[sid],' not in s
    s=s.replace('if(m>=10){', '''if(m>=16 && m<20){
   vec3 paint=texture(tex,tc).rgb;
   c=paint*(.58+.63*lit+.38*up);
   if(m==17)c=vec3(1.56,1.0,.64)*.66+paint*.55;
   if(m==18)c=vec3(1.19,.76,.40)*.69+paint*.48;
   if(m==19)c=paint*.41;
   ft*=.69;
 }else if(m>=10){''')
    if '# Desk blueprint' in s:
        s=s.replace('uniform mat3 basis;', 'uniform mat3 basis; uniform int deskVisible;')
        s=s.replace('if(m<20 && tick>=0.', 'if(m<20 && deskVisible==0 && tick>=0.')
        a=s.index('for n in range(3):',s.index('# Desk blueprint'))
        s=s[:a]+'# Vehicle on the drafting mat rendered from its OBJ below.\n'+s[s.index('for idx,cc in',a):]
        s=s.replace(' if not legacy:inst(roomV)',''' if not legacy:
  inst(roomV)
  ctx.disable(gl.CULL_FACE)
  prog["deskVisible"].value=1
  desk[0].use(0)
  inst(desk[1],(-468.,-36.,458.),ry(1.5707963268)*7.35)
  prog["deskVisible"].value=0
  img.use(0)''')
    return s
