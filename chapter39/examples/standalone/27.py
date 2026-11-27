import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
a = r['forward']
for k in ('test_reference_baseline_mae','test_mae'):
    print(f'{a[k]:.3f}')
