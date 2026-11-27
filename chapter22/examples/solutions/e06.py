import json
from pathlib import Path
x = json.loads(Path('data/samples.json').read_text(encoding='utf-8'))
print([r['batch_id'] for r in x['batches'] if not r['samples']])
