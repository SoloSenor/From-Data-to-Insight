from feature_lab.core import load, split, features, target
a, b, c = split(load("data/batches.csv"))
from feature_lab.core import engineer
import numpy as np
x = features(a)
print(np.array_equal(engineer(x)[:,:5], x))
