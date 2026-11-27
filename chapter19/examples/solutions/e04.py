from collections import defaultdict
v = defaultdict(set)
for k, n in [('A', 1), ('B', 2), ('B', 3)]:
    v[k].add(n)
print([k for k in v if len(v[k]) > 1])
