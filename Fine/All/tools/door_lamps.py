"""Check actual lamp geometry, openings and driving signals across both ZIPs.

Usage: python3 Fine/All/tools/door_lamps.py MTR4.zip MTR3.zip --report lamps.csv

The native 4.1.0-beta.2 BuiltVehicleModelHolder.matchesCondition uses
persistentVehicleData.getDoorValue for both door conditions, with no side
parameter. Test that contract separately from NTE's per-car sided lamps.
Never create fake animated door leaves to switch a lamp: ModelPropertiesPart
uses the same parts in getOpenDoorBounds and the doorway map.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import argparse
from collections import Counter
import csv
from functools import lru_cache
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile

INDEX = 'assets/mtr/mtr_custom_resources.json'
NTE = 'assets/mtr/ct3/'
CAB = {'cabopen': 'DOORS_OPENED', 'cabclosed': 'DOORS_CLOSED'}
SIDE = {1: 'DOORS_OPENED_LEFT', -1: 'DOORS_OPENED_RIGHT'}


def check(ok, *context):
    if not ok:
        raise ValueError(context)


def group(raw, name):
    marker = b'\ng ' + name.encode() + b'\n'
    first = raw.index(marker) + len(marker)
    end = raw.find(b'\ng ', first)
    faces = tuple(s for s in raw[first:end if end > 0 else None].splitlines() if s.startswith(b'f '))
    check(faces, name, 'empty lamp or door mesh')
    return faces


def points(raw):
    return raw[:raw.index(b'\nvt ')].split(b'\nv ')


def xyz_sign(positions, faces):
    sides = set()
    for face in faces:
        for vertex in face.split()[1:]:
            x = float(positions[int(vertex.partition(b'/')[0])].split()[0])
            check(abs(x) > 0.01, 'lamp/door face at vehicle centreline')
            sides.add(1 if x > 0 else -1)
    check(len(sides) == 1, 'group crosses both sides of car')
    return sides.pop()


def pose4(part, mounts):
    poses = []
    for name in part['positionDefinitions']:
        ref = mounts[name]
        for key, sign in (('positions', 1), ('positionsFlipped', -1)):
            for p in ref.get(key, []):
                poses.append([sign, sign*p.get('x', 0)/16, -p.get('y', 0)/16, -p.get('z', 0)/16])
    check(len(poses) == 1 and poses[0][1] == 0, part, poses)
    return poses[0]


def inspect(z4, z3, ids, adapters):
    def get(resource):
        return json.loads(z4.read('assets/' + resource.replace(':', '/', 1)))

    @lru_cache(None)
    def geometry(obj, leaves, cab):
        # Parse only the indexed entrance, moving leaf and cab groups.
        src = z4.read('assets/mtr/' + obj)
        dst = z3.read(NTE + obj)
        lamps, moving = {}, {}
        if leaves:
            original = group(src, 'entrylit')
            vertices = points(dst)
            check(points(src)[1:] == vertices[1:], obj, 'vertex order/values changed')
            split = []
            for tag in ('entrylit_pos', 'entrylit_neg'):
                faces = group(dst, tag)
                lamps[tag] = xyz_sign(vertices, faces), len(faces)
                split.extend(faces)
            check(Counter(original) == Counter(split), obj, 'lamp loss, duplication or remapping')
            for tag in leaves:
                moving[tag] = xyz_sign(vertices, group(dst, tag))
        if cab:
            for name in CAB:
                check(group(src, name) == group(dst, name), obj, name)
        return lamps, moving

    for cid, car in sorted(ids.items()):
        m, = (m for m in car['models'] if m['modelResource'].endswith('.obj'))
        props = get(m['modelPropertiesResource'])['parts']
        mounts = {p['name']: p for p in get(m['positionDefinitionsResource'])['positionDefinitions']}
        native = {}
        for p in props:
            if p.get('condition', '').startswith('DOORS_'):
                for name in p['names']:
                    check(name not in native and p['renderStage'] == 'ALWAYS_ON_LIGHT', cid, p)
                    native[name] = p['condition']
        leaf = {name: p for p in props if 'doorAnimationType' in p
                for name in p['names'] if name.startswith('door_')}
        expect = {'entrylit': 'DOORS_OPENED'} if leaf else {}
        if 'cabforward' in [g for p in props for g in p['names']]:
            expect.update(CAB)
        check(native == expect, cid, native, expect)
        info = json.loads(z3.read(NTE + 'cars/' + cid + '.json'))
        obj, _, parts = info['shapes'][0]
        check('mtr:' + obj == m['modelResource'], cid, obj)
        lamps, moving = geometry(obj, tuple(leaf), 'cabopen' in native)
        counted = Counter()
        switched = {}
        for names, stage, cond, dx, dz, poses, *_ in parts:
            if not dx and not cond.startswith('DOORS_'):
                continue
            check(len(poses) == 1 and poses[0][1] == 0, cid, names, poses)
            flip = poses[0][0]
            if dx:
                tag, = (g for g in names if g.startswith('door_'))
                ref = leaf[tag]
                side = moving[tag] * flip
                check(dx * side > 0 and dz and not cond, cid, tag, 'leaf side')
                check(all(abs(a-b) < 1e-6 for a, b in zip(poses[0], pose4(ref, mounts))), cid, tag)
                check(abs(dx - flip*ref['doorXMultiplier']/16) < 1e-6 and
                      abs(dz + flip*ref['doorZMultiplier']/16) < 1e-6, cid, tag, dx, dz)
                counted[side] += 1
            else:
                tag, = names
                check(tag not in switched and stage == 'light' and not dz, cid, tag, cond)
                switched[tag] = cond
                original = tag if tag in CAB else 'entrylit'
                ref, = (p for p in props if original in p['names'])
                check(poses[0] == pose4(ref, mounts), cid, tag, 'lamp mount')
                expected = native[tag] + '_ALL' if tag in CAB else SIDE[lamps[tag][0]*flip]
                check(cond == expected, cid, tag, cond, expected)
        check(counted[1] == counted[-1] and counted.total() == len(leaf), cid, counted)
        check(set(switched) == set(lamps) | set(native).intersection(CAB), cid, switched)
        if leaf:
            check(set(SIDE.values()) <= set(switched.values()), cid, switched)
        yield dict(id=cid, model=obj, leaves=len(leaf), left_leaves=counted[1], right_leaves=counted[-1],
                   native4=native.get('entrylit', ''), nte3_x_pos=switched.get('entrylit_pos', ''),
                   nte3_x_neg=switched.get('entrylit_neg', ''), nte3_cab=switched.get('cabopen', ''),
                   lamp_triangles=sum(n for s, n in lamps.values()))

    for cid in adapters:
        # Odd-length extensions use a mirrored middle section in NTE only.
        info = json.loads(z3.read(NTE + 'cars/' + cid + '.json'))
        obj, _, parts = info['shapes'][0]
        raw = z3.read(NTE + obj)
        vertices = points(raw)
        signals = Counter()
        for names, stage, cond, dx, dz, poses, *_ in parts:
            if not cond.startswith('DOORS_'):
                continue
            for name in names:
                sign = xyz_sign(vertices, group(raw, name))
                for flip, x, y, z in poses:
                    check(stage == 'light' and cond == SIDE[sign*flip] and not x, cid, name, cond)
                    signals[cond] += 1
        check(signals[SIDE[1]] == signals[SIDE[-1]] > 0, cid, signals)


def simulation(z3):
    """Use only the checked-out scripts. Do not execute unknown ZIP contents."""
    local = Path(__file__).resolve().parents[3] / 'compat' / 'mtr3'
    files = [(local / name).read_bytes() for name in ('display.js', 'joints.js', 'train.js')]
    check(z3.read(NTE + 'train.js') == b'\n'.join(files), 'NTE scripts do not match this checkout')
    # Stub just the matrix stack, GPU and couplings. Exercise the actual NTE
    # render loop across every combination of door sides on three vehicles.
    test = b"""
function Matrices() {
    var stack = [];
    this.z = 0;
    this.pushPose = function(){ stack.push(this.z); };
    this.popPose = function(){ this.z = stack.pop(); };
    this.translate = function(x,y,z){ this.z += z; };
}
function drawJoints() {}
const check = require('node:assert/strict');
const batches = ['DOORS_OPENED_LEFT','DOORS_OPENED_RIGHT','DOORS_OPENED_ALL','DOORS_CLOSED_ALL']
    .map(s => ({condition:s,holder:s}));
batches.push({dx:0.1,dz:1,holder:'L'}, {dx:-0.1,dz:1,holder:'R'});
let tests=0;
for (const mode of ['STANDARD','PLUG_SLOW_2','PLUG_FAST']) {
    const state = {slots:[0,1,2].map(i=>({id:'car',offset:0})),
                   cars:{car:{batches:batches,motion:mode}}, screens:{}};
    for (const rev of [false,true]) for (const f of [0,0.1,0.5,1]) for (let mask=0;mask<64;mask++) {
        const flags = bit => [0,1,2].map(i => !!(mask & (bit << (2*i))));
        const train = {isOnRoute:()=>true, isReversed:()=>rev, doorValue:()=>f,
                       doorLeftOpen:flags(1), doorRightOpen:flags(2)};
        const seen = [{},{},{}];
        render({drawCarModel:(key,i,m)=>{seen[i][key]=m.z;}},state,train);
        for (let i=0;i<3;i++) {
            const q=seen[i], active=(mask!==0 && f>0);
            for (const [key, side, bit] of [['L','LEFT',1],['R','RIGHT',2]]) {
                const open = !!(mask & (bit << (2*i))) && f>0;
                check.ok(key in q);
                check.equal(q[key] > 0, open);
                check.equal(('DOORS_OPENED_'+side) in q, open);
            }
            check.equal('DOORS_OPENED_ALL' in q, active);
            check.equal('DOORS_CLOSED_ALL' in q, !active);
        }
        tests++;
    }
}
console.log(tests, 'NTE door-state simulations passed');
"""
    subprocess.run(['node', '-'], input=b'\n'.join([files[0], files[-1], test]), check=True, timeout=20)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mtr4')
    ap.add_argument('mtr3')
    ap.add_argument('--report', type=Path)
    args = ap.parse_args()
    with ZipFile(args.mtr4) as z4, ZipFile(args.mtr3) as z3:
        simulation(z3)
        native = {v['id']: v for v in json.loads(z4.read(INDEX))['vehicles']}
        trains = json.loads(z3.read(INDEX))['custom_trains']
        plans = [json.loads(z3.read(NTE + 'trains/' + key[4:] + '.json')) for key in trains]
        used = {cid for plan in plans for cid in plan['cars']}
        check(used <= set(native) and (len(trains) < 170 or used == set(native)), 'fleet coverage')
        adapters = {plan['infill'] for plan in plans if plan.get('infill')}
        rows = list(inspect(z4, z3, {cid: native[cid] for cid in used}, adapters))
    if args.report:
        with args.report.open('w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    print(len(plans), 'consists,', len(rows), 'cars,', len(adapters), 'NTE adapters,',
          sum(r['leaves'] for r in rows), 'leaves,',
          sum(bool(r['native4']) for r in rows), 'MTR 4 native / NTE sided cars,',
          sum(bool(r['nte3_cab']) for r in rows), 'NTE full-train cab pairs')


if __name__ == '__main__':
    main()
