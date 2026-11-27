import numpy as np

x = np.array([[100, 102, 98], [98, 101, 103]])
w = np.array([0.25, 0.5, 0.25])
print((x @ w).tolist())
