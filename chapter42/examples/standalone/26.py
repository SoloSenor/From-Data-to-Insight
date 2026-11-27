import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
a,b=sorted(r["candidates"],key=lambda c:c["rank"])[:2]
print([x>y for x,y in zip(a["fold_mae"][-2:],b["fold_mae"][-2:])])
