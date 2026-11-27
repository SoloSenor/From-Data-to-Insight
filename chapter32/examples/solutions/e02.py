from itertools import product
pairs = list(product([1, 5], repeat=2))
print(sum(sum(pair) == 6 for pair in pairs)/len(pairs))
