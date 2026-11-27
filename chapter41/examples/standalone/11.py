from feature_lab.core import load, split, features, target
a, b, c = split(load("data/batches.csv"))
from feature_lab.core import engineer
print(engineer(features(a)).shape)
