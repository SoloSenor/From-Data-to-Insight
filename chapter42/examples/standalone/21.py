import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
print([f["validation_rows"] for f in r["validation_folds"]])
