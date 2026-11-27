import numpy as np
from bootstrap_lab.core import resample
x = [2, 4, 6]
print(np.array_equal(resample(x, 20, 32), resample(x, 20, 32)))
