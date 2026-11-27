import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())
c = r['classification']['thresholded_linear']
print(c['tp'], c['fn'], c['fp'], c['tn'])
