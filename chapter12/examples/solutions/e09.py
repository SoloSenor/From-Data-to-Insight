import numpy as np

values = np.array([0.0, np.nan, 2.0, np.inf])
finite = np.isfinite(values)
print(values[finite].tolist(), int(np.count_nonzero(~finite)))
