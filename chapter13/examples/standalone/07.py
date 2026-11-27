import numpy as np

values = np.array([1.0, 2.0, 3.0])
out = np.full(3, -1.0)
np.square(values, out=out, where=values > 1)
print(out.tolist())
