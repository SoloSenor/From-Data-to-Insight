import numpy as np

raw = np.array([5, 7, 9, 11])
work = raw[1:3].copy()
work[0] = 0
print(raw.tolist(), work.tolist())
