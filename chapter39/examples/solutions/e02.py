from split_lab.core import forward, load
r = load('data/batches.csv')
a,b,_ = forward(r)
print(a[-1][1],b[0][1])
