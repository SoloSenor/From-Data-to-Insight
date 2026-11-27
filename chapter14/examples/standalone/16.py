import numpy as np

A = np.array([[1.0, 1.0], [1.0, 1.000001]])
b = np.array([2.0, 2.000001])
change = np.array([0.0, 0.00001])
x = np.linalg.solve(A, b)
y = np.linalg.solve(A, b + change)
print(np.linalg.cond(A) > 1e6)
print(np.round(y - x, 3).tolist())
print(np.allclose(A @ y, b + change))
