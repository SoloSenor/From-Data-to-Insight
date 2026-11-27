from tuning_lab.core import load, partition, features, target
a, g, b = partition(load("data/batches.csv"))
from tuning_lab.core import folds
x = features(a)
windows = list(folds().split(x))
print([int(va[0]-tr[-1]-1) for tr,va in windows])
