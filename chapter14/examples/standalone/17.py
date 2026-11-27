import numpy as np

A = np.ones((3, 1))
b = np.array([2.0, 4.0, 6.0])
x, _, rank, _ = np.linalg.lstsq(A, b, rcond=None)
print(f'{x[0]:.3f}', rank)
print(float(np.round(np.linalg.norm(A @ x - b) ** 2, 6)))
