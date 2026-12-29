"""Compatibility imports for this series and the stand-alone model tools."""
from pathlib import Path
import sys
if str(Path(__file__).resolve().parents[2]) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from detail.geometry import Atlas, Mesh, add, sub, mul, dot, cross, norm, unit
