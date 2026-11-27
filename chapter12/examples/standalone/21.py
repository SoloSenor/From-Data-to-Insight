import numpy as np

raw = np.array([2, 1, 5, 8])
mask = raw >= 5
picked = raw[mask]
picked[:] = 99
print(raw.tolist(), np.shares_memory(raw, picked))
raw[mask] = 0
print(raw.tolist())
