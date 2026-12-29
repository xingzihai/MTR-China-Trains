# SPDX-License-Identifier: AGPL-3.0-only
"""Supersample the fixed original Velocity rig without changing its geometry."""

import os
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
p = Path("Promo/Velocity/source/vehicle.py").resolve()
s = p.read_text()
s = (
    s.replace("W,H=1920,1080", "W,H=3840,2160")
    .replace("2*f/W", "4*f/W")
    .replace("2*f/H", "4*f/H")
    .replace("114/H", "228/H")
)
os.environ["VELOCITY_TMP"] = str(here)
sys.argv = [str(p), "Rail", "hxd3d"]
exec(compile(s, str(p), "exec"), dict(__file__=str(p), __name__="__main__"))
