import numpy as np

u = np.array([2.0, 0.0])
for v in (np.array([0.0, 3.0]), np.zeros(2)):
    denom = np.linalg.norm(u) * np.linalg.norm(v)
    print(float(u @ v / denom) if denom else 'undefined')
