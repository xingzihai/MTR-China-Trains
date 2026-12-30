# SPDX-License-Identifier: AGPL-3.0-only
"""Urban body and badge corrections on the Precision OBJ / atlas layout.

Use with the most recent overlay reader. Several disjoint sets of vehicles
share an atlas. Each step consumes the texture written by the previous one.
"""
from importlib import import_module


MODULES = (
    'urban_emblems',
    'lr_numbers',
    'ua.emblems',
    'u1.emblems',
    'u1.hkt',
    'u1.crt',
    'u2.emblems',
    'u2.csm_emblem',
    'u3.emblems',
    'u4.emblems',
    'u5.emblems',
    'u6.emblems',
    'u7.emblems',
    'u8.emblems',
)


def apply(vs, read, write):
    for name in MODULES:
        import_module('.'+name, __package__).apply(vs, read, write)
    return 'Urban corrections applied in '+str(len(MODULES))+' passes'
