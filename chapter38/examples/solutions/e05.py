from predict_lab.core import load, split
r = load('data/batches.csv')
a,b = split(r,26)
print(sorted({q[0] for q in r} - {q[0] for q in a+b}))
