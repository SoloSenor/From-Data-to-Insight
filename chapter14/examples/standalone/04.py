import numpy as np

x = np.ones((2, 3))
w = np.ones(3)
print((x @ w).shape)
print((x @ w[:, None]).shape)
