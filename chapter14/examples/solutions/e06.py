import numpy as np

A = np.array([[3, 1], [1, 1]])
b = np.array([10, 6])
x = np.linalg.solve(A, b)
print(np.round(x, 4).tolist(), np.allclose(A @ x, b))
