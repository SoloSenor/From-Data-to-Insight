import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
best=min(r["candidates"],key=lambda c:c["mean_mae"])
print(best["alpha"])
