import numpy as np

counts = np.array([3, 0, 2, 4])
print(np.add.reduce(counts))
print(np.add.accumulate(counts).tolist())
