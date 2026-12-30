"""Sample the same eased door command on the DISCO clock before applying MTR travel."""
from bisect import bisect_left
from retime import samples
def command(q):
    u=min(1.,max(0.,(q-54.)/39.))
    return u*u*(3.-2.*u)
COMMANDS=sorted(set(command(t-1680) for _,t in samples(1728,1776)))
assert COMMANDS[0]==0. and COMMANDS[-1]==1.
def plate_index(q):
    cmd=command(q)
    right=min(len(COMMANDS)-1,bisect_left(COMMANDS,cmd))
    if right and abs(COMMANDS[right-1]-cmd)<abs(COMMANDS[right]-cmd):
        return right-1
    return right
