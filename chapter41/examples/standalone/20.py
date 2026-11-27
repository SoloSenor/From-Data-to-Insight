import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
s = r["k3_training_scores"]
print(max(s,key=s.get))
