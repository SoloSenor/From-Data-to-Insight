control = {'P01': 8, 'P02': 20}
treated = {'P02': 23, 'P01': 9}
print([treated[k]-control[k] for k in sorted(control)])
