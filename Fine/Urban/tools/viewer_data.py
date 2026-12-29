"""Export this series to WebGL. Use --pack for the release ZIP with nameplates."""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'All/tools'))
from web_stock import main

if __name__=='__main__':
    main(ROOT)
