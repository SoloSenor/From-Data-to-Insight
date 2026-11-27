from itertools import product
pairs = list(product([0, 1], repeat=2))
print(sum(sum(x) >= 1 for x in pairs), sum(sum(x) == 1 for x in pairs))
