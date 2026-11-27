import numpy as np

passing = np.array([[True, False, True], [False, False, False]])
print(passing.sum(axis=1).tolist())
print(passing.any(axis=1).tolist())
print(passing.all(axis=1).tolist())
print(np.all(np.array([], dtype=bool)))
