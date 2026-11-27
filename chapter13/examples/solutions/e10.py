import numpy as np

x = np.array([10, np.nan, np.inf, 20, -np.inf])
values = x[np.isfinite(x)]
print(float(np.median(values)) if values.size else 'NA')
