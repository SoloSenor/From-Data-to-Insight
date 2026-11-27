import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
a,b=sorted(r["candidates"],key=lambda c:c["rank"])[:2]
print(f"{b['mean_mae']-a['mean_mae']:.3f}")
