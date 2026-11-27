from split_lab.core import audit, load, partition
r = [q for q in load('data/batches.csv') if q[1] < 29]
a = audit(*partition(r,'row'))
print(a['eval_rows'],a['shared_batches'])
