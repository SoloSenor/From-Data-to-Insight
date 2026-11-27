import numpy as np

A = np.array([[1, 1], [2, 1]])
b = np.array([8, 11])
x = np.linalg.solve(A, b)
print(x.tolist())
print(np.allclose(A @ x, b, rtol=0, atol=1e-12))
