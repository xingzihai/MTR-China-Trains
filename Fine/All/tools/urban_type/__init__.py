# SPDX-License-Identifier: AGPL-3.0-only
"""Photograph-based urban lettering. Apply to the revised emblem meshes."""
from importlib import import_module

MODULES=tuple('u'+k+'.emblems' for k in '1234567a8')


def apply(vs,read,write):
    for name in MODULES:
        import_module('.'+name,__package__).apply(vs,read,write)
    return 'Urban lettering, seven fleet atlases and one mesh'
