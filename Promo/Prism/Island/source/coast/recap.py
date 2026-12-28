"""Rebuild the first 48 frames in a fresh output area after the LED patch.
Normally use trainshot.py instead to export the complete six shots.
"""
import os
from pathlib import Path
if __name__=='__main__':
    assert os.environ.get('COAST_TMP') and not (Path(os.environ['COAST_TMP'])/'scene.mp4').exists(), 'Use a fresh COAST_TMP directory'
    import trainshot as filming
    filming.cars=filming.keys[:2]
    filming.run()
