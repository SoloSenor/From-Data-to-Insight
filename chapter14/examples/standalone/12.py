import numpy as np

v = np.array([3.0, 4.0])
u = np.array([2.0, 0.0])
projection = (v @ u) / (u @ u) * u
residual = v - projection
print(projection.tolist(), residual.tolist())
print(residual @ u)
