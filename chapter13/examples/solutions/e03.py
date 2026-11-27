import numpy as np

present = np.array([[True, False, True], [False, False, True]])
print(present.sum(axis=1).tolist())
print(present.sum(axis=0).tolist())
