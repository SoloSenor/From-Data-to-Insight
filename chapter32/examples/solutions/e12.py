from statistics import mean
batches = [[2, 4], [6, 8], [10, 12]]
sample = [batches[i] for i in (0, 2, 2)]
print(f'{mean(map(mean,sample)):.3f}', f'{mean(v for b in sample for v in b):.3f}')
