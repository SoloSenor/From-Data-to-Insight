import json
from pathlib import Path
m = json.loads(Path('outputs/report.json').read_text())['mae']
print(f"{m['baseline']:.3f} {m['linear']:.3f}")
print(f"{m['baseline'] - m['linear']:.3f}")
