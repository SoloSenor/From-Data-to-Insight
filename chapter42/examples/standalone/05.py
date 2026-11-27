from tuning_lab.core import load, partition, features, target
a, g, b = partition(load("data/batches.csv"))
print(max(r[-1] for r in a),b[0][1])
