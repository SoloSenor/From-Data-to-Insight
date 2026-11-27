from hashlib import sha256
import json
from pathlib import Path
from time_audit.core import load
x = json.loads(load('data')['lineage.json'])
print(x['input_sha256'] == sha256(Path('data/events.csv').read_bytes()).hexdigest())
