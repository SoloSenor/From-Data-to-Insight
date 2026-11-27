from feature_lab.core import load, split, features, target
a, b, c = split(load("data/batches.csv"))
print(a[-1][1],b[0][1],c[0][1])
