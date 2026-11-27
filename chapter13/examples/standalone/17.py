import numpy as np

raw = np.array([[100, 103, 98], [107, 112, 110]])
bias = np.array([0, 1, -1])
print((raw - bias).tolist())
