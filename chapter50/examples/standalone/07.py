import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
lo, hi = r['primary']['fixed_change_interval_pp']
print(f'primary interval: [{lo:+.1f}, {hi:+.1f}] pp')
print(f"pilot authorized: {r['decision']['pilot_authorized']}")
