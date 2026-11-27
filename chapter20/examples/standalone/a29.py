import json
from ship_join.core import load
x = json.loads(load('data')['lineage.json'])['totals']
print(x['input_rows'], x['joined_rows'], x['total_kg'])
print(x['matched_kg'] + x['unmatched_kg'] == x['total_kg'])
