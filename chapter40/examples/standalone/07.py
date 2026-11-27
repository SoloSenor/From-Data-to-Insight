from pipeline_lab.core import load, target
rows = load('data/batches.csv')
print(len(target(rows)))
