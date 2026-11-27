import numpy as np

a = np.array([[1, 2, 3], [4, 5, 6]])
print(a.sum(axis=0).tolist())
print(a.sum(axis=1).tolist())
print(a.sum())
