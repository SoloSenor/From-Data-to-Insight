import numpy as np

A = np.array([[1, 1], [2, 1]])
B = np.array([[8, 4], [11, 5]])
X = np.linalg.solve(A, B)
print(X.tolist())
print(np.allclose(A @ X, B))
