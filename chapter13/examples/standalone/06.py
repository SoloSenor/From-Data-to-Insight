import numpy as np

pairwise = np.maximum([1, 7, 2], [3, 4, 9])
print(pairwise.tolist())
print(np.max(pairwise))
