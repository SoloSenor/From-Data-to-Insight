from itertools import product
rows = list(product(range(1, 7), repeat=4))
hits = sum(6 in row for row in rows)
print(hits, len(rows), f'{hits / len(rows):.6f}')
