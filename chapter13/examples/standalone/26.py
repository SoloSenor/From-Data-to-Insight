import numpy as np

x = np.array([[2.0, np.nan, 4.0], [np.nan, np.nan, np.nan]])
valid = np.isfinite(x)
count = valid.sum(axis=1)
total = np.where(valid, x, 0.0).sum(axis=1)
mean = np.full(2, np.nan)
np.divide(total, count, out=mean, where=count > 0)
print(count.tolist())
print(mean.tolist())
