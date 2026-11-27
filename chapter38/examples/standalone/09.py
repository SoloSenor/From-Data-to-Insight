from predict_lab.core import load, mae
r = load('data/batches.csv')
print(f'{mae([q[3] for q in r], [q[4] for q in r]):.3f}')
