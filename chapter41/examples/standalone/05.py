from feature_lab.core import load, split, features, target
a, b, c = split(load("data/batches.csv"))
print(features(a).shape,target(a).shape)
