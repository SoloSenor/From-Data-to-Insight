from statistics import mean
batches = [[4, 6], [9, 9, 9, 9]]
print(f'{mean(map(mean,batches)):.3f}')
print(f'{mean(v for b in batches for v in b):.3f}')
