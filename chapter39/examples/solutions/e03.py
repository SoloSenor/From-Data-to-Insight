from split_lab.core import partition, load
r = [q for q in load('data/batches.csv') if q[1] < 29]
a,b = partition(r,'row')
print(len({x[0] for x in a}&{x[0] for x in b}))
