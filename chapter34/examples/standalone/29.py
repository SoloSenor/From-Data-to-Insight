import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
print(r['direction'], r['practical_margin'])
