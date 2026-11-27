import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
print(r["validation_folds"][-1]["validation_end"])
