from tuning_lab.core import load, partition, features, target
a, g, b = partition(load("data/batches.csv"))
from statistics import median
print(f"{median(target(a)):.3f}")
