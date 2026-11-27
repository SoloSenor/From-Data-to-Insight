import json
from pathlib import Path
rows = json.loads(Path('outputs/report.json').read_text())['scenarios']
print([r['scenario'] for r in rows if r['ci_low'] is None])
