from predict_lab.core import load
print(len({r[0] for r in load('data/batches.csv')}))
