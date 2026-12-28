"""Indexed world primitives with per-instance 3-D material, dimensions and colour."""
import numpy as np
from math import *
from functools import lru_cache
# Normal of an oriented cuboid specified face-by-face to avoid shading creases on every diagonal.
def cube():
 points=[]
 for side in (-1,1):
  for axis in range(3):
   n=[0.,0.,0.];n[axis]=side
   corners=[]
   for a,b in [(-1,-1),(-1,1),(1,1),(1,-1)]:
    v=[0.,0.,0.];v[axis]=side*.5;v[(axis+1)%3]=a*.5;v[(axis+2)%3]=b*.5
    corners.append(v+n)
   order=[0,2,1,0,3,2] if side>0 else [0,1,2,0,2,3]
   points.extend(corners[o] for o in order)
 return np.array(points,dtype='f')
@lru_cache(4096)
def rgb(c):
 if isinstance(c,str):c=int(c.strip('#'),16)
 return (((c>>16)&255)/255,((c>>8)&255)/255,(c&255)/255)
def adjust(c,k):
 return tuple(x*k for x in rgb(c))
class Scene:
 def __init__(self):
  self.items=[]
 def obj(self,xyz,u,v,w,c,mat):
  self.items.append((*xyz,*u,*v,*w,*((rgb(c)) if isinstance(c,(int,str)) else c),mat))
 def box(self,x,y,z,w,h,d,c,mat=0):
  self.obj((x,y,z),(w,0.,0.),(0.,h,0.),(0.,0.,d),c,mat)
 def spin(self,x,y,z,w,h,d,yaw,c,mat=0):
  a,b=cos(yaw),sin(yaw);self.obj((x,y,z),(a*w,0,b*w),(0,h,0),(-b*d,0,a*d),c,mat)
 def beam(self,start,end,w,c,mat=0,h=None):
  ax,ay,az=start;bx,by,bz=end
  dx,dy,dz=bx-ax,by-ay,bz-az
  l=sqrt(dx*dx+dy*dy+dz*dz);q=sqrt(dx*dx+dz*dz)
  if l<.0001:return
  if h is None:h=w
  if q<.00001:u=(w,0,0);v=(0,0,h)
  else:
   u=(w*dz/q,0,-w*dx/q)
   h/=l;v=(-h*dx*dy/q,h*q,-h*dz*dy/q)
  self.obj(((ax+bx)/2,(ay+by)/2,(az+bz)/2),u,(dx,dy,dz),v,c,mat)
 def upload(self,ctx,program,base):
  data=np.ascontiguousarray(self.items,dtype='f')
  buf=ctx.buffer(data)
  va=ctx.vertex_array(program,[(base,'3f 3f','point','face'),(buf,'3f 3f 3f 3f 3f 1f /i','origin','basisX','basisY','basisZ','rgb','mat')])
  return buf,va,len(data)
