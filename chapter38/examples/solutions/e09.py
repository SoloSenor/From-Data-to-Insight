import json
from pathlib import Path
c = json.loads(Path('outputs/report.json').read_text())
m = c['classification']['thresholded_linear']
print(5*m['fn'] + m['fp'])
