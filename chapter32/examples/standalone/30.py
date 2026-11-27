import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
m = r['methods'][1]
print(f"Mean: {m['estimate']:.2f}; batches: {m['units']}")
print(f"Nominal 95% batch percentile: [{m['lower']:.3f}, {m['upper']:.3f}]")
