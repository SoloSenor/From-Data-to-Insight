import json
from pathlib import Path
r = json.loads(Path('outputs/report.json').read_text())['observational']
print(r['crude_unit_difference'], r['equal_block_difference'])
