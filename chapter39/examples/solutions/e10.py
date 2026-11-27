import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
a = r['forward']
print(f"{a['test_reference_baseline_mae'] - a['test_mae']:.3f}")
