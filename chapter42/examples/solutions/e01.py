from tuning_lab.core import load, partition, features, target
a, g, b = partition(load("data/batches.csv"))
print(a[-1][1])
