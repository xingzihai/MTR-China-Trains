"""Door pose in the local coordinates of the OBJ. Progress runs from 0 to 1."""
# SPDX-License-Identifier: AGPL-3.0-only
from math import sin,pi,copysign

# Delay first slide until the leaves start to come out of the jamb.
# MTR adds a fixed 0.05 model units to both the 1.68 and 1.72 leaves,
# so the X term cannot be approximated by a single percentage of travel.
CLEARANCE=.05/16

def motion(progress):
    if not 0<=progress<=1:raise ValueError('Expected progress in [0, 1]')
    return min(1.,10.*progress),sin(progress*pi*.5)


def pose(x,z,progress):
    out,slide=motion(progress)
    return x*out/16+(copysign(CLEARANCE,x) if x else 0.), -z*slide/16


CURVE=[tuple(round(x,9) for x in motion(i/24)) for i in range(25)]
