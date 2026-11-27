import numpy as np

parts = np.array([[3, 1], [1, 1], [2, 6]])
row_total = parts.sum(axis=1, keepdims=True)
share = parts / row_total
print(row_total.shape, share.tolist())
print(share.sum(axis=1).tolist())
