import numpy as np

u, v = np.array([1, 0]), np.array([1, 1])
print(f'{(u @ v) / (np.linalg.norm(u) * np.linalg.norm(v)):.3f}')
