a = {'B02': 12, 'B01': 10}
b = {'B01': 72, 'B02': 68}
print([(k,a[k],b[k]) for k in sorted(a.keys() & b.keys())])
