from split_lab.core import forward, load
r = load('data/batches.csv')
a,b,c = [{v[0] for v in q} for q in forward(r)]
print(bool(a&b or a&c or b&c))
