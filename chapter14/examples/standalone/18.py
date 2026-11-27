import numpy as np

R = np.array([[0, -1], [1, 0]])
v = np.array([3, 4])
print((R @ v).tolist())
print(np.linalg.norm(v), np.linalg.norm(R @ v))
