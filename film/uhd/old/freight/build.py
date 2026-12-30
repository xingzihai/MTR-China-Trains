# SPDX-License-Identifier: AGPL-3.0-only
"""UHD re-render of the two-parallax-layer freight and local travel plates."""
from pathlib import Path
import subprocess as sp
src=Path("film/edit/motion/freight")
d=Path(__file__).parent
c=(d/'../coast/coast.cpp').read_text()
w=(src/'world.hpp').read_text()
for a,b in [
 ('A=2240,B=1000,SS=A*B, R=2,C=R*A,Ht=R*B','A=4480,B=2000,SS=A*B, R=4,C=2*A,Ht=2*B'),
 ('(i+2)*.00195f','(i*.5f+1.75f)*.00195f'),
 ('(j-axis-160),ay=(i-177.f)','(j*.5f-axis-160.25f),ay=(i*.5f-177.25f)'),
 ('(ix+.5f)*.5f','(ix+.5f)*.25f'), ('(iy+.5f)*.5f','(iy+.5f)*.25f'),
 ('ix>15 && ix<C-15 && iy>15 && iy<Ht-15','ix>30 && ix<C-30 && iy>30 && iy<Ht-30'),
 ('6,-6,-6*C,6*C,15,-15,-15*C,15*C','12,-12,-12*C,12*C,30,-30,-30*C,30*C'),
 ('160.f-seconds*v*9.4f','320.f-seconds*v*18.8f'),
 ('160.f-seconds*v*16.8f','320.f-seconds*v*33.6f'),
 ('min(999,j)*2240','min(1999,j)*4480'),
 ('2240000+y+x','8960000+y+x'),
 ('(j-620.f)/277.f','(j-1240.5f)/554.f'),
 ('90+int(560*','180+int(1120*'),('127+int(376.f*','254+int(752.f*')
]:
 assert a in w,a
 w=w.replace(a,b)
c=c[:c.index('// Match off-axis')]+w+c[c.index('extern "C" void frame'):]
c=c.replace('atls(sky,panel,u);','atls(sky,panel,u,kph);')
(d/'freight.cpp').write_text(c)
sp.check_call(['g++','-shared','-fPIC','-O3','-ffast-math','-std=c++17','-fopenmp','-march=native',str(d/'freight.cpp'),'-o',str(d/'freight.so')])
