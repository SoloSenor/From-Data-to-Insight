import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
print(all(f["last_train_label_day"]<f["validation_start"]
          for f in r["validation_folds"]))
