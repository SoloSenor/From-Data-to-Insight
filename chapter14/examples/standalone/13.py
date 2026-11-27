import numpy as np

x = np.array([[3, 4], [0, 12]])
print(np.linalg.norm(x, axis=1).tolist())
print(np.linalg.norm(x))
