import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
for k in ('test_baseline_mae','test_mae'):
    print(f'{r[k]:.3f}')
