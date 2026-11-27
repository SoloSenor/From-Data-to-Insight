import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
print(r['train']['learned_medians']==r['test']['learned_medians'])
