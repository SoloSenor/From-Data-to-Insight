import numpy as np

S = np.array([[2, 0], [0, 1]])
R = np.array([[0, -1], [1, 0]])
v = np.array([1, 0])
print((S @ R @ v).tolist())
print((R @ S @ v).tolist())
