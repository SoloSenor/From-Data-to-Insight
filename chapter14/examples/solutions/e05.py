import numpy as np

v, u = np.array([2, 5]), np.array([0, 2])
p = (v @ u) / (u @ u) * u
print(p.tolist(), np.linalg.norm(v - p))
