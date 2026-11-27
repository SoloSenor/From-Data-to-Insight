import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
print(r['synthetic'], r['decision'])
print(f"{r['sensitivity_not_a_ci']['point']:.2f}")
