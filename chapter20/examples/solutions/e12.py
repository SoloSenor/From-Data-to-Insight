import json
from hashlib import sha256
from pathlib import Path
from ship_join.core import load
actual = sha256(Path('data/sites.csv').read_bytes()).hexdigest()
expected = json.loads(load('data')['lineage.json'])['input_sha256']['sites.csv']
print(actual == expected)
