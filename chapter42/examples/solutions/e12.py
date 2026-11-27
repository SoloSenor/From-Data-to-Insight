from tuning_lab.core import load, partition, features, target
a, g, b = partition(load("data/batches.csv"))
from tuning_lab.core import folds
x = features(a)
windows = list(folds().split(x))
print(len(set(windows[0][0]) & set(windows[1][0])))
