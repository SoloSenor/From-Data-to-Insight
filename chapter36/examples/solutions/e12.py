import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
p,m = r['plan'],r['metrics']
print('gain',m['conversion']['low'] > p['min_gain'])
print('guardrail',m['complaint']['high'] <= p['max_harm'])
