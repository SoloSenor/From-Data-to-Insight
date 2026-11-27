import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
print([round(f["baseline_mae"],3) for f in r["validation_folds"]])
