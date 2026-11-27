import json
from pathlib import Path
rs = json.loads(Path('outputs/report.json').read_text())['scenarios']
widest = max(rs, key=lambda r: r['ci_high']-r['ci_low'])
print(widest['scenario'])
