import numpy as np
x = np.array([[1, 0, 1], [0, 0, 0]])
print(x.any(axis=0).astype(int).tolist())
