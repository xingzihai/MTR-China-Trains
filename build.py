"""Build all three source sets, the single distribution ZIP and a checksum."""
# SPDX-License-Identifier: AGPL-3.0-only
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PACK = ROOT / 'ChinaTrains-All-MTR4-1.21.4.zip'

def run(project):
    script = ROOT / 'Fine' / project / 'tools' / 'build.py'
    subprocess.run([sys.executable, '-B', str(script)], cwd=script.parents[1], check=True)

if __name__ == '__main__':
    for project in ('Rail', 'Metro', 'Urban', 'All'):
        run(project)
    digest = sha256()
    with PACK.open('rb') as src:
        for block in iter(lambda: src.read(1 << 20), b''):
            digest.update(block)
    PACK.with_suffix('.zip.sha256').write_text(f'{digest.hexdigest()}  {PACK.name}\n', encoding='ascii')
