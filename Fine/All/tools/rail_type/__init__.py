# SPDX-License-Identifier: AGPL-3.0-only
"""Lettering refinements after rail_revision. See the artwork notes for credits."""
from importlib import import_module

STAGES=('latin','cr4','cr2','cr3','hxd','hxdno','df','freight','tra')

def apply(vs,read,write):
    results={}
    for stage in STAGES:
        results[stage]=import_module('.'+stage,__name__).apply(vs,read,write)
    return results
