import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
print(f"{r['pooled_beta'][1]:.3f} {r['adjusted_beta'][1]:.3f}")
