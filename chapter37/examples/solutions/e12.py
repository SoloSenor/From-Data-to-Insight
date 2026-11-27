import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
print(all(g['slope'] < 0 for g in r['groups'].values()))
