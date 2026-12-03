"""Run the upstream gates on this fork with the hardware guard (fork-local, B002).

scripts/gates.py starts G3 and G4 as plain subprocesses; this wrapper runs G1, G2, G5, G6 and LINKS
through gates.py unchanged and runs G3/G4 itself under docs/n3/tools/hwguard.py, with the guard
summary in the output. Logs go to work/n3/gates/.

Usage (repo root):  .venv/Scripts/python.exe -X utf8 docs/n3/tools/gates_guarded.py [--base upstream/main]
Another checkout (B006, e.g. an upstream branch clone without docs/n3/):
  ... gates_guarded.py --root work/n3/qa/<name> --label <name>   (logs: work/n3/gates/<name>/;
  the guard covers that checkout via HWGUARD_ROOT; the n3diag step runs only if the checkout has it)
FFmpeg for G2 comes from SHRAMKO_FFMPEG / PATH as in upstream. AGPL-3.0-or-later.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

HOME = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
ROOT = HOME
LOGDIR = os.path.join(HOME, 'work', 'n3', 'gates')
TOOLS = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def run(name, cmd, env):
    log = os.path.join(LOGDIR, name + '.log')
    os.makedirs(os.path.dirname(log), exist_ok=True)
    with open(log, 'w', encoding='utf-8') as fh:
        rc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=fh, stderr=subprocess.STDOUT).returncode
    tail = open(log, encoding='utf-8', errors='replace').read().strip().splitlines()[-3:]
    print(f'{name:<6} {"PASS" if rc == 0 else "FAIL"} rc={rc}  ' + ' | '.join(t.strip()[:90] for t in tail))
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='upstream/main')
    ap.add_argument('--root', help='checkout to test (default: this one)')
    ap.add_argument('--label', help='log subfolder name under work/n3/gates/')
    a = ap.parse_args(argv)
    global ROOT, LOGDIR
    if a.root:
        ROOT = os.path.abspath(a.root)
    if a.label:
        LOGDIR = os.path.join(HOME, 'work', 'n3', 'gates', a.label)
    env = dict(os.environ, PYTHONIOENCODING='utf-8',
               PYTHONPATH=TOOLS + os.pathsep + os.environ.get('PYTHONPATH', ''), HWGUARD_ROOT=ROOT)
    rcs = [
        run('G1-G2-G5-G6-LINKS', [PY, '-X', 'utf8', 'scripts/gates.py', '--skip', 'G3,G4', '--base', a.base], env),
        run('G3-guarded', [PY, '-X', 'utf8', os.path.join(TOOLS, 'hwguard.py'), 'scripts/simulate_waiting.py'], env),
        run('G4-guarded', [PY, '-X', 'utf8', '-m', 'pytest', '-q', '-p', 'hwguard', 'tests'], env),
    ]
    if os.path.isdir(os.path.join(ROOT, 'docs', 'n3', 'tools', 'n3diag')):
        rcs.append(run('n3diag', [PY, '-X', 'utf8', '-m', 'pytest', '-q', 'docs/n3/tools/n3diag/tests'], env))
    print('all passed' if not any(rcs) else 'FAILURES: %d' % sum(1 for r in rcs if r))
    return 1 if any(rcs) else 0


if __name__ == '__main__':
    sys.exit(main())
