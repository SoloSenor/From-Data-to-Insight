import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())['methods']
print(f"{r[1]['width']/r[0]['width']:.2f}")
