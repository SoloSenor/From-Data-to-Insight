import numpy as np

x = np.array([[1, 2], [3, 4]])
print(np.concatenate([x, [[5, 6]]], axis=0).tolist())
