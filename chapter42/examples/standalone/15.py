import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
for c in r["candidates"]:
    print(c["alpha"],f"{c['mean_mae']:.3f}")
