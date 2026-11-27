import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
a = r['validation_mae']
print(min(a,key=a.get))
