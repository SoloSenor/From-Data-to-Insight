import numpy as np

num = np.array([1, 0, 2])
den = np.array([2, 0, 2])
result = np.full(num.shape, np.nan)
with np.errstate(divide='raise', invalid='raise'):
    np.divide(num, den, out=result, where=den > 0)
print(result.tolist())
