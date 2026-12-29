"""Compatibility entry point. The test now covers every vehicle in the pack."""
# SPDX-License-Identifier: AGPL-3.0-only
import runpy
from pathlib import Path

if __name__=='__main__':
    runpy.run_path(str(Path(__file__).with_name('check_fleet.py')),run_name='__main__')
