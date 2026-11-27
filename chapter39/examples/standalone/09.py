from split_lab.core import forward, load
r = load('data/batches.csv')
print([len(q) for q in forward(r)])
