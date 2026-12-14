"""Supply offline HTML figures for the same Quarto cells used by GitHub."""
from pathlib import Path
import base64
import csv
import json
import os

from src.strain import simulate

ROOT = Path(__file__).resolve().parents[1]


def is_html():
    path = os.environ.get('QUARTO_EXECUTE_INFO')
    return bool(path and json.loads(Path(path).read_text())['format']['identifier']['target-format'] == 'html')


def figure(name, alt):
    if is_html():
        print(f'<div class="plot" id="{name}" aria-label="{alt}"></div>')
    else:
        print(f'![{alt}](figures/{name}.png)')


def explorer():
    """Embed the exact synthetic doubles and statistics, with no network calls."""
    c = json.loads((ROOT/'config/115.json').read_text())
    x, t, _, y = simulate(c)
    with (ROOT/'results/sensitivity.csv').open() as f:
        stats = list(csv.DictReader(f))
    payload = dict(c=c, x=x.tolist(), t=t.tolist(), stats=stats,
                   strain=base64.b64encode(y.astype('<f8').tobytes()).decode('ascii'))
    script = (ROOT/'reports/assets/linked.js').read_text()
    print('<script>\n' + script.replace('/*DATA*/', json.dumps(payload)) + '\n</script>')
