from split_lab.core import partition, load
r = load('data/batches.csv')
print(partition(r,'group')==partition(r[::-1],'group'))
