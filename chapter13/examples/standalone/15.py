import numpy as np

values = [0, 10, 20, 30]
print(np.percentile(values, [25, 50, 75], method='linear').tolist())
