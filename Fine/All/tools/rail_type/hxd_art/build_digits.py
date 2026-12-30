# SPDX-License-Identifier: AGPL-3.0-only
from fontTools.svgLib.path import parse_path
from fontTools.pens.basePen import BasePen
import numpy as np,json,mapbox_earcut
from pathlib import Path
# Measurements from HXD3D 0164 and HXD3C 0323. Letter box 64 x 100.
paths={
'H':'M0 0 H25 V5 H18 V44 H46 V5 H39 V0 H64 V5 H57 V95 H64 V100 H39 V95 H46 V50 H18 V95 H25 V100 H0 V95 H7 V5 H0 Z',
'X':'M0 0 H25 V5 H18 L33 39 L48 5 H41 V0 H63 V5 H55 L36 46 L58 95 H64 V100 H37 V95 H45 L28 57 L12 95 H20 V100 H0 V95 H5 L25 50 L5 5 H0 Z',
'D':'M0 0 H26 C51 0 60 21 60 50 C60 80 49 100 26 100 H0 V95 H8 V5 H0 Z M20 5 V95 H26 C42 95 47 74 47 50 C47 21 41 5 26 5 Z',
'C':'M55 1 L59 27 H55 C50 14 45 5 33 5 C19 5 13 27 13 50 C13 76 19 94 34 94 C46 94 53 84 57 70 L62 72 C58 88 50 100 32 100 C11 100 0 78 0 50 C0 22 12 0 32 0 C45 0 49 9 51 1 Z',
'0':'M32 0 C56 0 64 27 64 50 C64 73 56 100 32 100 C8 100 0 73 0 50 C0 27 8 0 32 0 Z M32 5 C17 5 13 28 13 50 C13 72 17 95 32 95 C47 95 51 72 51 50 C51 28 47 5 32 5 Z',
'1':'M1 10 C10 10 19 8 25 0 H29 V89 Q29 95 35 95 H45 V100 H0 V95 H12 Q17 95 17 89 V16 H1 Z',
'2':'M0 100 V94 C16 65 46 46 46 21 C46 12 41 5 30 5 C20 5 13 10 13 17 C13 21 16 21 16 27 C16 37 1 38 1 25 C1 11 13 0 30 0 C48 0 58 9 58 24 C58 49 28 59 8 90 H42 Q52 90 55 73 H59 L57 100 Z',
'3':'M7 28 C-1 26 1 14 7 8 Q15 0 30 0 C47 0 56 11 56 23 Q56 41 36 47 C51 50 61 59 61 74 C61 90 47 100 30 100 C14 100 0 90 0 77 C0 65 15 66 15 77 Q15 82 12 85 Q16 95 30 95 C43 95 48 86 48 74 C48 55 37 50 20 50 V45 C39 45 44 36 44 23 C44 12 38 5 29 5 Q15 5 12 15 C19 23 14 30 7 28 Z',
'4':'M38 0 H46 V67 H62 V73 H46 V90 Q46 95 52 95 H59 V100 H17 V95 H28 Q34 95 34 90 V73 H0 V66 Z M34 18 L6 67 H34 Z',
'5':'M6 0 H55 L52 11 H12 L9 43 Q18 36 31 36 C48 36 60 48 60 68 C60 88 46 100 28 100 C12 100 0 90 0 79 C0 68 16 68 15 79 L13 86 Q15 95 28 95 C43 95 47 81 47 68 C47 50 40 42 29 42 Q17 42 7 51 H3 Z',
'6':'M12 51 Q22 38 35 38 C51 38 62 51 62 68 C62 88 49 100 32 100 C10 100 0 81 0 54 C0 21 14 0 36 0 Q59 0 59 17 C59 27 44 26 45 17 L47 12 Q47 5 36 5 C19 5 12 27 12 51 Z M13 61 C13 84 20 95 32 95 C44 95 49 84 49 68 C49 53 43 44 33 44 Q20 44 13 61 Z',
'7':'M5 0 H62 V5 C42 39 35 66 35 92 C35 103 21 103 21 93 C21 64 37 39 54 11 H17 Q9 11 5 27 H0 Z',
'8':'M17 48 C6 41 1 34 1 24 C1 10 14 0 31 0 C48 0 59 10 59 23 Q59 37 42 46 C56 54 62 63 62 74 C62 90 48 100 31 100 C12 100 0 90 0 76 Q0 59 17 48 Z M36 43 Q50 35 50 23 C50 12 43 5 31 5 C21 5 13 11 13 22 Q13 33 36 43 Z M23 51 Q11 61 11 76 C11 88 19 95 31 95 C42 95 51 88 51 76 Q51 65 23 51 Z'}
class Pen(BasePen):
 def __init__(self):
  super().__init__(None);self.out=[]
 def _moveTo(self,q):self.out.append([q])
 def _lineTo(self,q):self.out[-1].append(q)
 def _curveToOne(self,b,c,d):
  a=self.out[-1][-1]
  for t in np.arange(1,7)/6:
   self.out[-1].append(tuple((1-t)**3*u+3*(1-t)**2*t*v+3*(1-t)*t*t*w+t**3*x for u,v,w,x in zip(a,b,c,d)))
 def _closePath(self):
  p=self.out[-1]
  if p[-1]==p[0]:p.pop()
def build():
 art={}
 for k,s in paths.items():
  pen=Pen()
  parse_path(s,pen)
  loops=[]
  for j,p in enumerate(pen.out):
   q=np.array(p,dtype=float)
   q[:,1]=100-q[:,1]
   area=np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1))
   if (area>0)!=(j==0):q=q[::-1]
   loops.append(q)
  pts=np.round(np.concatenate(loops),3)
  ends=np.array([len(x) for x in loops],dtype=np.uint32).cumsum()
  tri=mapbox_earcut.triangulate_float64(pts,ends).reshape(-1,3)
  art[k]=[pts.tolist(),ends.tolist(),tri.tolist()]
 art['9']=[[[round(62-x,3),round(100-y,3)] for x,y in art['6'][0]],*art['6'][1:]]
 Path(__file__).with_name('digits.json').write_text(json.dumps(art,separators=(',',':')))

if __name__ == '__main__':
 build()
