"""Shared geometry and ray tracer interface for the China Urban Rail fleet. Needs Python, Pillow, NumPy and g++."""
import json
import os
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
        car = vehicles[name]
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


def draw(renderer,width,height,samples,eye,target,fov,sky,cars,atlas,scene):
    tris = np.concatenate([cars,scene.triangles()])
    params = struct.pack("=6i19f", width,height,samples,len(tris),*atlas.size,
                         *eye,*target,fov,*np.ravel(sky))
    data = params+atlas.tobytes()+tris.tobytes()
    pixels = subprocess.run([renderer],input=data,stdout=subprocess.PIPE,check=True,
                            env={**os.environ,"OMP_NUM_THREADS":os.getenv("OMP_NUM_THREADS","8")}).stdout
    return Image.frombytes("RGB",(width,height),pixels)
