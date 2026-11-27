import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
print(f"{r['forward']['test_mean_signed_error']:.3f}")
