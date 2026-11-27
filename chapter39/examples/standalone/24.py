import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
for a in r['diagnostic_splits'].values():
    print(f"{a['batch_memory_mae']:.3f}")
