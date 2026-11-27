import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
v = r["validation_mae"]
print(max(v,key=v.get))
