"""Run a normal analysis or Markdown build and catch unintended HTML writes."""
from pathlib import Path
import hashlib
import subprocess
import sys


def snapshot():
    return {p: (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
            for p in Path('reports').rglob('*.html')}


if __name__ == '__main__':
    before = snapshot()
    subprocess.run(sys.argv[1:], check=True)
    after = snapshot()
    changes = [str(p) for p in before.keys() | after.keys() if before.get(p) != after.get(p)]
    if changes:
        raise SystemExit(f'Unexpected HTML changes during a Markdown-only build: {changes}')
    print('No HTML files written.')
