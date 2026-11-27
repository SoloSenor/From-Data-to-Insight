import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
w = next(c for c in r["candidates"] if c["rank"] == 1)
f=w["fold_mae"]
print(f.index(max(f))+1)
