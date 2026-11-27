import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
print([s['scenario'] for s in r['scenarios'] if s['p_holm'] < r['family_alpha']])
