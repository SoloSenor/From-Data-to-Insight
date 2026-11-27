import json
from time_audit.core import load
x = json.loads(load('data')['lineage.json'])
print(sum(x['status_counts'].values()) == x['input_rows'])
print(x['status_counts']['included'], x['included_kg'])
