import json
from pathlib import Path
obj = json.loads(Path('data/samples.json').read_text(encoding='utf-8'))
print(sorted(obj), len(obj['batches']))
