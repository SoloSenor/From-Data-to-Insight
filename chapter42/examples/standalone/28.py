import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
print(f"{r['test_mae']:.3f}",f"{r['test_baseline_mae']:.3f}")
