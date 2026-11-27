import numpy as np

a = np.array([[1, 2], [3, 4]])
b = np.array([[5, 6]])
c = np.array([[7], [8]])
print(np.concatenate((a, b), axis=0).tolist())
print(np.concatenate((a, c), axis=1).tolist())
