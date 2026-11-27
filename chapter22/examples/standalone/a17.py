import json
from pathlib import Path
import pandas as pd
obj = json.loads(Path('data/samples.json').read_text(encoding='utf-8'))
x = pd.json_normalize(obj['batches'], 'samples', ['batch_id'])
print(len(x), x['batch_id'].tolist())
