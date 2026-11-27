import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
v = r["validation_mae"]
print(f"{v['engineered_k3']-v['engineered_all']:.3f}")
