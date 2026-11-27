import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
w = next(c for c in r["candidates"] if c["rank"] == 1)
from statistics import mean
print(abs(mean(w["fold_mae"])-w["mean_mae"])<1e-12)
