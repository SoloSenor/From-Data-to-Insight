import numpy as np

raw = np.array([2, 1, 5, 8])
part = raw[1:3]
part[0] = 99
print(raw.tolist(), np.shares_memory(raw, part))
