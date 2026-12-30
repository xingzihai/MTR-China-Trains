# SPDX-License-Identifier: AGPL-3.0-only
"""Launch the P2 scene, encode, and review stages in the prepared project."""
from pathlib import Path
import argparse
import os
import signal
import subprocess as sp
import sys
import time


def configure_cpus(spec):
    available = sorted(os.sched_getaffinity(0))
    if spec:
        picked = set()
        for part in spec.split(','):
            lo, _, hi = part.partition('-')
            if not lo.isdecimal() or (hi and not hi.isdecimal()):
                raise SystemExit('Use CPU numbers or ranges, e.g. 0-3,8-11')
            first, last = int(lo), int(hi or lo)
            if not 0 <= first <= last <= max(available):
                raise SystemExit('Invalid CPU range')
            picked.update(range(first, last+1))
    else:
        picked = set(available[::2][:len(available)//2])
    if len(picked)<4 or not picked.issubset(available):
        raise SystemExit('Select at least four available logical CPUs with --cpus')
    os.sched_setaffinity(0, picked)
    print('Allowed CPU IDs', sorted(os.sched_getaffinity(0)))


def render():
    if not Path('work/logs/cards.ok').is_file():
        sp.run(['bash', 'task.sh', 'cards'], check=True)
    jobs = {}
    try:
        for script in ('render.sh', 'encode.sh'):
            jobs[script] = sp.Popen(['bash', script], start_new_session=True)
        while jobs:
            for script, proc in list(jobs.items()):
                status = proc.poll()
                if status is None:
                    continue
                if status:
                    raise SystemExit(f'{script} failed. Check scenes.log, work/logs and work/encode.log before resuming.')
                del jobs[script]
            if jobs:
                time.sleep(2)
    finally:
        for proc in jobs.values():
            try:
                os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            proc.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cpus', help='logical CPUs to use, defaults to half the available set')
    parser.add_argument('step', choices=('all','finish','check'), nargs='?', default='all')
    args = parser.parse_args()
    if sys.flags.optimize:
        raise SystemExit('Disable PYTHONOPTIMIZE before launching')
    configure_cpus(args.cpus)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    if args.step == 'all':
        render()
    sp.run(['bash','complete.sh'] + (['check'] if args.step=='check' else []), check=True)
    print('Verified P2 in work/render/Promo/Prism/UHD/DISCO-4K/')


if __name__ == '__main__':
    main()
