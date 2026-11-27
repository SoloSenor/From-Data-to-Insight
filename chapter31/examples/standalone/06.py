from itertools import product
pairs = list(product([2, 4, 6], repeat=2))
print(len(pairs), pairs[1], pairs[3])
