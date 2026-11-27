import numpy as np

maps = np.array([[[1, 0], [0, 1]], [[0, -1], [1, 0]]])
v = np.array([[3], [4]])
print((maps @ v).shape)
print((maps @ v).tolist())
