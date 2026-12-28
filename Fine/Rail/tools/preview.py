"""Shared geometry and ray tracer interface for the Chinese Rail fleet. Needs Python, Pillow, NumPy and g++."""
import json
import os
import random,math
from math import cos,sin,radians
import struct
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "pack" / "assets"


def resource(name):
    namespace, path = name.split(":", 1)
    return ASSETS / namespace / path


def _normal_codes(normals):
    """Store each smooth unit normal as an exact-in-float 24 bit octahedron.

    Codes occupy slots 15..17, RGB for scenery and otherwise unused for OBJ
    triangles. Y is the pole. Turning the car around negates both 12 bit
    octahedron coordinates, so no trigonometry or precision loss occurs.
    Zero is reserved for face-normal shading of legacy or handmade geometry.
    """
    projected=normals/np.maximum(1.e-12,np.abs(normals).sum(axis=1,keepdims=True))
    pair=projected[:,[0,2]]
    folded=np.copysign(1-np.abs(pair[:,::-1]),pair)
    a=np.where(projected[:,1:2]<0,folded,pair)
    u,v=np.rint((a+1)*2047.5).astype(np.int32).T
    return np.where(np.any(normals!=0,axis=1),1+u*4096+v,0)


@lru_cache(None)
def obj(path):
    """Read mesh.py OBJ groups in their native order for door animation."""
    data=path.read_text("ascii")
    header,*groups=data.split("\ng ")
    vertex,rest=header.split("\nvt ",1)
    uv,normal=rest.split("\nvn ",1)
    xyz=np.fromstring(vertex.split("\nv ",1)[1].replace("\nv "," "),sep=" ",dtype=np.float32).reshape(-1,3)
    uv=np.fromstring(uv.replace("\nvt "," "),sep=" ",dtype=np.float32).reshape(-1,2)
    vn=np.fromstring(normal.replace("\nvn "," "),sep=" ",dtype=np.float32).reshape(-1,3)
    codes=_normal_codes(vn)
    chunks=[]
    for raw in groups:
        group,faces=raw.split("\n",1)
        if group.startswith(("hit_", "tail", "ref_", "cabopen")):continue
        if group in ("headlight", "light", "cabclosed"):kind=11
        elif group=="interior":kind=12
        elif group=="glass" or group.startswith("pane_"):kind=13
        elif path.name.startswith(("rail_","bogie_")):kind=14
        else:kind=10
        faces=" ".join(line[2:] for line in faces.splitlines() if line.startswith('f '))
        if not faces:continue
        i,j,k=(np.fromstring(faces.replace('/',' '),sep=' ',dtype=np.int32).reshape(-1,3)-1).T
        block=np.empty((len(i)//3,19),np.float32)
        block[:,:15].reshape(-1,3,5)[:,:,:3]=xyz[i].reshape(-1,3,3)
        block[:,:15].reshape(-1,3,5)[:,:,3:]=uv[j].reshape(-1,3,2)
        block[:,15:18]=codes[k].reshape(-1,3)
        block[:,18]=kind
        if path.name.startswith('rail_'):
            # The narrow 16/24/26px track tiles cover polished rail, rubber,
            # and power strips. Wide tiles are unpolished concrete or pavers.
            span=np.ptp(block[:,4:15:5],axis=1)
            block[(span==0)|(span>32/512),18]=15
        chunks.append(block)
    return np.concatenate(chunks) if chunks else np.empty((0,19),np.float32)


def half_turn(tris):
    """Rotate positions and smooth normals around Y in place."""
    tris[:,0:15:5]*=-1
    tris[:,2:15:5]*=-1
    a=tris[:,15:18]
    a[:]=np.where(a>0,16777216.-a+1.,0.)


def train(vehicles, consist):
    pieces, textures = [], set()
    front = 0
    for name in consist:
        car = vehicles[name if name in vehicles else 'cn_'+name]
        z = front - car["length"]/2
        for key, shift in [("models", 0), ("bogie1Models", car["bogie1Position"]),
                           ("bogie2Models", car["bogie2Position"])]:
            model = car[key][0]
            textures.add(model["textureResource"])
            tris = obj(resource(model["modelResource"])).copy()
            props = json.loads(resource(model["modelPropertiesResource"]).read_text())
            if props["parts"][0]["positionDefinitions"] == ["back"]:
                half_turn(tris)
            tris[:, 2:15:5] += z - shift
            pieces.append(tris)
        front -= car["length"]
    assert len(textures) == 1, "Expected the pack's shared atlas"
    return np.concatenate(pieces), Image.open(resource(textures.pop())).convert("RGBA")


class Scenery:
    """Build procedural voxel landscapes. These are preview geometry only."""
    def __init__(self, side):
        self.cubes, self.beams = [], []
        self.side = side

    def box(self, x, y, z, w, h, d, color, material=0):
        self.cubes.append((x*self.side, y, z, w, h, d, *color, material))

    def beam(self, a, b, thickness, color):
        a, b = np.array(a), np.array(b)
        length = np.linalg.norm(b-a)
        tangent = (b-a)/length
        width = np.cross(tangent, [0, 1, 0])
        width = width / np.linalg.norm(width)
        depth = np.cross(width, tangent)
        transform = np.array([width*thickness, tangent*length, depth*thickness])
        self.beams.append(((a+b)/2, transform, (*color, 0)))

    def triangles(self):
        # Eight corners of each cube, split into twelve triangles.
        verts = np.array([[x, y, z] for x in [-.5, .5] for y in [-.5, .5] for z in [-.5, .5]])
        quads = np.array([[0,1,3,2], [4,5,7,6], [0,1,5,4], [2,3,7,6], [0,2,6,4], [1,3,7,5]])
        indices = quads[:, [0,1,2,0,2,3]].reshape(-1,3)
        cubes = np.array(self.cubes).reshape(-1,10)
        coords = cubes[:,None,:3]+verts*cubes[:,None,3:6]
        beams = [(verts@mat+origin)*[self.side,1,1] for origin,mat,_ in self.beams]
        coords = np.concatenate([coords, np.array(beams).reshape(-1,8,3)])
        materials = np.concatenate([cubes[:,6:], np.array([m for _,_,m in self.beams]).reshape(-1,4)])
        result = np.zeros((len(coords),12,19), dtype=np.float32)
        result[:,:,:15].reshape(-1,12,3,5)[:,:,:,:3] = coords[:,indices,:]
        result[:,:,15:] = materials[:,None,:]
        return result.reshape(-1,19)


def tracks(scene, elevated):
    box, beam = scene.box, scene.beam
    concrete, steel, cable = (176,171,159), (127,136,141), (46,55,63)
    box(0, -.35, -102, 5.8, .45, 234, concrete, 2)
    box(0, -.116, -102, 3.65, .086, 234, (146,143,141), 2)
    if elevated:
        for side in [-1, 1]:
            box(side*2.63, -.035, -102, .48, .23, 234, (173,173,164))
            box(side*2.91, .05, -102, .12, .47, 234, (205,204,191))
            box(side*2.91, -.43, -102, .12, .19, 234, (146,153,158))
        box(0, -1.10,-102, 4.89,1.17,234,(174,179,176))
        for z in range(4,-214,-12):
            box(0,-1.88,z,5,.46,1.82,concrete)
            box(0,-3.06,z,2.81,2.29,1.5,concrete)
    for z in np.arange(-214, 13, .62):
        box(0, -.033, z, 2.59, .11, .26, concrete, 3)
        for x in [-.75, .75]:
            box(x, .039, z, .35, .045, .21, (85,81,76))
            for e in [-.121, .121]:
                box(x+e, .065, z, .057, .053, .09, (77,72,66))
    for x in [-.75, .75]:
        box(x, .072, -102, .156, .024, 234, (118,91,78))
        box(x, .103, -102, .035, .068, 234, (113,88,76))
        box(x, .159, -102, .079, .042, 234, (174,174,166), 1)

    # Contact wire at the collector height. Messenger wire sags between steel masts.
    box(0, 5.389, -102, .018, .018, 234, cable)
    for z in range(13 if elevated else 3, -239, -39):
        for x in (-2.90,-2.64):
            box(x, 3.45, z, .05, 7.6, .29, steel)
        box(-2.77, 3.45, z, .25, 7.6, .064, steel)
        box(-2.77, .02, z, .48, 1.07, .56, (144,143,138))
        box(-2.77, 1.34, z, .35, .42, .33, (225,188,68))
        beam((-2.75,6.99,z),(.38,6.40,z),.083,steel)
        beam((-2.75,5.14,z),(-.63,6.59,z),.076,steel)
        beam((-1.81,5.77,z),(.04,5.40,z),.045,steel)
        for j in range(5):
            box(-2.31+j*.082, 6.91-j*.0155, z, .047, .18, .19, (77,78,75))
        def span(j):
            return (0,5.84+.62*((j-4)/4)**2,z-j*39/8)
        for k in range(8):
            _, y, depth = span(k)
            beam(span(k),span(k+1),.022,cable)
            box(0,(y+5.39)/2,depth,.011,y-5.39,.011,cable)


def landscape(scene, elevated):
    rng = random.Random(804 if elevated else 993)
    box = scene.box
    ground = -4 if elevated else -.27
    box(0,ground-.5,-42,320,1,340,(132,163,78),3)
    # Low stepped ridges, distant woodland and cloud banks.
    for x in (41,67,102):
        for i in range(-165, 30, 3):
            y = max(0,round((sin(i/11+x)*2 + cos(i/14+.2*x)*2 + 4 + rng.uniform(-1,1))*x/62)-2)
            color = (87,124,104) if x == 41 else (74,112,118)
            box(-x,y/2-3,i,23,y+2,3,color,3)
    for _ in range(21):
        x,z = rng.uniform(-125,-26),rng.uniform(-171,40)
        y = rng.uniform(10,16)
        for k in range(rng.randint(3,8)):
            box(x+rng.uniform(-12,12),y+rng.randrange(4),z+rng.uniform(-8,8),
                rng.uniform(5,11),rng.uniform(.6,1.9),rng.uniform(6,11),(261,257,246),6)
    for ix in range(0,72):
        x = rng.randrange(-40,-10)
        z = rng.randrange(-100,23)
        if -21<x and -33<z<10 and elevated:
            continue
        height = rng.randint(3,7) if not elevated else rng.randint(4,8)
        shade = rng.choice([(79,127,65),(52,97,63),(81,139,87),(105,148,71),(136,157,61)])
        box(x,ground+height*.4,z,.79,height*.8,.79,(103,80,51))
        for k in range(4):
            w = rng.randint(2,4)
            box(x+rng.randrange(-1,2),ground+height-1-k*.64,z+rng.randrange(-1,2),w,2,w,shade,4)
    if elevated:
        # Scattered high-rises on the valley floor.
        for x,z,w,h in [(-46,-97,4,10),(-51,-84,4,9),(-38,-85,5,9),
                        (-42,-81,3,11),(-32,-76,3,10),(-25,-66,3,8),
                        (-24,-78,3,10),(-20,-78,3,9)]:
            color = rng.choice([(206,199,185),(167,186,193),(183,195,204)])
            box(x,ground+h/2,z,w,h,w,color)
            box(x,ground+h+.4,z,w*.72,.8,w*.65,(134,154,168))
            for y in np.arange(ground+1,ground+h-.4,1.4):
                box(x,y,z,w+.1,.6,w+.1,(94,122,142))
            for a in range(1, w, 2):
                box(x+w/2+.035,ground+h/2,z-w/2+a,.14,h-.26,.14,color)
                box(x-w/2+a,ground+h/2,z+w/2+.035,.14,h-.26,.14,color)
    else:
        for k in range(320):
            x,z = rng.uniform(2.99,8),rng.uniform(-40,10)
            h = rng.uniform(.11,.47)
            box(x,ground+h/2,z,.12,h,.12,rng.choice([(96,142,55),(161,171,57),(134,169,66)]),3)
            if rng.random()<.10:
                box(x,ground+h,z,.13,.15,.13,rng.choice([(236,191,74),(248,242,217),(224,102,61)]))



def draw(renderer,width,height,samples,eye,target,fov,sky,cars,atlas,scene):
    tris = np.concatenate([cars,scene.triangles()])
    params = struct.pack("=6i19f", width,height,samples,len(tris),*atlas.size,
                         *eye,*target,fov,*np.ravel(sky))
    data = params+atlas.tobytes()+tris.tobytes()
    pixels = subprocess.run([renderer],input=data,stdout=subprocess.PIPE,check=True,
                            env={**os.environ,"OMP_NUM_THREADS":os.getenv("OMP_NUM_THREADS","8")}).stdout
    return Image.frombytes("RGB",(width,height),pixels)
