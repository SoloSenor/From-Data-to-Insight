from statistics import mean
batches = [[2, 2], [8, 8, 8, 8]]
print(mean(map(mean, batches)), mean(y for b in batches for y in b))
