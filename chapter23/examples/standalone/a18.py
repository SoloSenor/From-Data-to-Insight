import json
x = json.loads('[{"iron_pct":null},{"iron_pct":0},{}]')
print([(bool('iron_pct' in r), r.get('iron_pct')) for r in x])
