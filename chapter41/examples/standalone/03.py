from feature_lab.core import load, split, features, target
a, b, c = split(load("data/batches.csv"))
print([len(q) for q in (a,b,c)])
