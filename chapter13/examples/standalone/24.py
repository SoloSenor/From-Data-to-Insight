import numpy as np

before = np.array([[100, 103], [107, 112]])
after = before - np.array([0, 1])
joined = np.stack([before, after], axis=0)
print(joined.shape)
print((joined[1] - joined[0]).tolist())
