from split_lab.core import fit, forward, load
r = load('data/batches.csv')
print(fit(forward(r)[0])[0])
