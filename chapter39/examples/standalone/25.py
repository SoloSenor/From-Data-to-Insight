import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
for v in r['forward']['validation'].values():
    print(f'{v:.3f}')
