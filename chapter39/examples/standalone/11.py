from split_lab.core import forward, load
r = load('data/batches.csv')
print([min(v[1] for v in q) for q in forward(r)])
