import numpy as np

num, den = np.array([1.0]), np.array([0.0])
with np.errstate(divide='raise'):
    print(np.where(den > 0, num / den, np.nan))
