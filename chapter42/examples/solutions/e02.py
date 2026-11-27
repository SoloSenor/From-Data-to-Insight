from tuning_lab.core import load, partition, features, target
a, g, b = partition(load("data/batches.csv"))
print(len(b),b[0][1])
