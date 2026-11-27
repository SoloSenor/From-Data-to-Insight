from pipeline_lab.core import load, features
rows = load('data/batches.csv')
print(features(rows).shape)
