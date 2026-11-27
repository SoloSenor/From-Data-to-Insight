import numpy as np

A = np.arange(1, 7).reshape(2, 3)
B = np.array([[1], [0], [-1]])
print((A @ B).shape)
print((A @ B).tolist())
