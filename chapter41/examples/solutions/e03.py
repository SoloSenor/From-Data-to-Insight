from feature_lab.core import load, split, features, target
a, b, c = split(load("data/batches.csv"))
print(sum(map(len,(a,b,c))))
