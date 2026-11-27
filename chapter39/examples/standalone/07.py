from split_lab.core import partition, load
r = load('data/batches.csv')
print(partition(r,'group',39) == partition(r,'group',39))
