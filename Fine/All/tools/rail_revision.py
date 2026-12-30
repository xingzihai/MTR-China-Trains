"""Rail emblems after the v1.3.0 model, seating, signage and texture passes.

The patch functions read the current overlay so shared atlases retain changes
from previous steps. The released resource packs contain only the results.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from importlib import import_module

STAGES = ('rail_side', 'cr_badges', 'rail1_badges', 'rail2_badges', 'rail3_badges', 'rail3_ink', 'rail4_badges', 'rail5_badges', 'rail6_badges', 'rail7_badges')

def apply(vs, read, write):
    reports = {}
    for name in STAGES:
        reports[name] = import_module(name).apply(vs, read, write)
    return reports
