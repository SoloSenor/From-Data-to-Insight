import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
for method in r['methods']:
    print(method['method'], f"{method['width']:.3f}")
