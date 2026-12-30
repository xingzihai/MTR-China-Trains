"""MTR door travel in OBJ metres. Progress is normalized to one full stroke."""
# SPDX-License-Identifier: AGPL-3.0-only
from math import sin, cos, pi, copysign

# In MTR 4.1.0-beta.2 the argument of getDoorAnimationX/Z is the native
# door clock, not stroke completion. A full plug stroke takes 0.5 or 0.75.
DURATION={'PLUG_FAST':.5, 'PLUG_SLOW_2':.75, 'STANDARD':.5}
CLEARANCE=.05/16


def motion(progress,mode='PLUG_FAST'):
    if not 0<=progress<=1:raise ValueError('Expected progress in [0, 1]')
    if mode not in DURATION:raise ValueError('Unsupported door motion '+str(mode))
    if mode=='STANDARD':
        # Keep the sign of the multiplier for door-side selection only.
        return 0.,(1.-cos(progress*pi))*.5
    return min(1.,20.*DURATION[mode]*progress),sin(progress*pi*.5)


def pose_metres(dx,dz,progress,mode='PLUG_FAST'):
    out,slide=motion(progress,mode)
    # Even at rest plug doors have clearance of 0.05 model units. Pocket
    # doors have no such bias, even with nonzero side multipliers.
    bias=copysign(CLEARANCE,dx) if dx and mode!='STANDARD' else 0.
    return dx*out+bias,dz*slide


def pose(x,z,progress,mode='PLUG_FAST'):
    return pose_metres(x/16,-z/16,progress,mode)


def part_pose(part,progress):
    return pose(part['doorXMultiplier'],part['doorZMultiplier'],progress,part['doorAnimationType'])


CURVE=[tuple(round(x,9) for x in motion(i/24)) for i in range(25)]
