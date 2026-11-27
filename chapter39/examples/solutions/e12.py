from split_lab.core import audit, load, partition
r = load('data/batches.csv')
for seed in (39,40):
    print(audit(*partition(r,'row',seed))['shared_batches'])
