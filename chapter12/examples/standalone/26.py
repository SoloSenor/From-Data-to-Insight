import numpy as np

x = np.array([0.0, np.nan, np.inf, 5.0])
print(np.isnan(x).tolist())
okay = np.isfinite(x)
print(okay.tolist(), x[okay].tolist())
