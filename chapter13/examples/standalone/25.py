import numpy as np

values = np.array([10.0, np.nan, np.inf, -np.inf])
print(np.isnan(values).tolist())
print(np.isfinite(values).tolist())
print((values == np.nan).tolist())
