import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
print(round(r['sse']['pooled']),round(r['sse']['adjusted']))
