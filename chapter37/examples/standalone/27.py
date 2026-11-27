import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
print({k:round(v['slope'],2) for k,v in r['groups'].items()})
