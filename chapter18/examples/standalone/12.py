observed = [8, 10]
low, high = 6, 12
n = len(observed) + 1
print(f'observed mean: {sum(observed) / len(observed):.1f}')
print(f'scenario bounds: {(sum(observed) + low) / n:.1f} to {(sum(observed) + high) / n:.1f}')
