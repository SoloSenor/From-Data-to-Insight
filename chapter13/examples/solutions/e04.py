import numpy as np

x = np.array([[2, 10], [4, 20]])
print((x - x.mean(axis=0, keepdims=True)).tolist())
