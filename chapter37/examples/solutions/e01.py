a,b = {'A':2,'B':4},{'C':8,'B':7}
print([(a[k],b[k]) for k in sorted(a.keys() & b.keys())])
