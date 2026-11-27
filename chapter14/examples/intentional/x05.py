import numpy as np

u, v = np.zeros(2), np.ones(2)
with np.errstate(invalid='raise'):
    print((u @ v) / (np.linalg.norm(u) * np.linalg.norm(v)))
