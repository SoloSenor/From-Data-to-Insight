from split_lab.core import audit, load, partition
r = [q for q in load('data/batches.csv') if q[1] < 29]
a = audit(*partition(r,'group'))
print(a['eval_batches'],a['shared_batches'])
