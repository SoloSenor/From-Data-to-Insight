import json
from pathlib import Path
rows = json.loads(Path('outputs/report.json').read_text())['scenarios']
print([(r['scenario'],r['method']) for r in rows])
