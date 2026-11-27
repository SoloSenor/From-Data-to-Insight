import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
for name, mae in r["validation_mae"].items():
    print(name,f"{mae:.3f}")
