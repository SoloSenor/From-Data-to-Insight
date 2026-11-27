import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
f=r["validation_folds"][0]
print(f["train_end"],f["last_train_label_day"],f["validation_start"])
