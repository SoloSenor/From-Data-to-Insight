import numpy as np

a = np.array([[2, 0], [1, 0], [5, 1]])
print(a[a > 0].tolist())
rows = a[:, 1] > 0
print(a[rows].tolist(), a[rows].shape)
