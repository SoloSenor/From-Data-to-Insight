from tuning_lab.core import load, partition, features, target
a, g, b = partition(load("data/batches.csv"))
print([r[1] for r in g])
