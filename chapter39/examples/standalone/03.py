from split_lab.core import load
r = load('data/batches.csv')
print(len(r),len({q[0] for q in r}))
