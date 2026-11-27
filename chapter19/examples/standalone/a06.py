from collections import defaultdict
variants = defaultdict(set)
for event, value in [('E1', 7), ('E1', 7), ('E2', 8), ('E2', 9)]:
    variants[event].add(value)
print({k: len(v) for k, v in variants.items()})
