from pipeline_lab.core import load, split
rows = load('data/batches.csv')
print([len(a) for a in split(rows)])
