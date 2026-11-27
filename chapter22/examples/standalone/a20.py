import json
row = {'batch_id': '001', 'iron_pct': None}
print(json.dumps(row, allow_nan=False, sort_keys=True))
