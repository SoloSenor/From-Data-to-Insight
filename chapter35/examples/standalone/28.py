import json
from pathlib import Path
for r in json.loads(Path('outputs/report.json').read_text())['scenarios']:
    print(f"{r['scenario']}: {r['p']:.4f} -> {r['p_holm']:.4f}")
