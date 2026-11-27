from itertools import product
rows = list(product([0, 1], repeat=3))
print(sum(sum(row) >= 2 for row in rows) / len(rows))
