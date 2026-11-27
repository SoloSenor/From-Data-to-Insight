from pathlib import Path
from hashlib import sha256
import json
from repeat_qc.core import render
raw = Path('data/lab_events.csv').read_bytes()
meta = json.loads(render(raw)['lineage.json'])
print(meta['input_sha256'] == sha256(raw).hexdigest())
