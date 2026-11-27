import numpy as np

a = np.array([[1, 2, 3], [4, 6, 8]])
mean = a.mean(axis=1, keepdims=True)
print(mean.shape)
print((a - mean).tolist())
