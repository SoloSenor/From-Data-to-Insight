import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
for k,v in r['validation_mae'].items():
    print(k,f'{v:.3f}')
