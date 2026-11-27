cutoff = 10
known = {'intake':9,'recheck':13}
print(sorted(k for k,t in known.items() if t <= cutoff))
