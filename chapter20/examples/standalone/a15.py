from collections import Counter
left = Counter(['A', 'A', 'B'])
right = Counter(['A', 'A', 'A', 'C'])
print(sum(n * right[k] for k, n in left.items()))
