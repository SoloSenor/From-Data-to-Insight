import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
print("moisture" in r["selected_by_candidate"]["engineered_k3"])
