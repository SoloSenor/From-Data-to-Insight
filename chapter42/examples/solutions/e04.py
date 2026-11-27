import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
f=r["validation_folds"][-1]
print(f["validation_start"]-f["train_end"]-1)
