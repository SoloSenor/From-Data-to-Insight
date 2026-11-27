g = {'A': [8,9], 'B': [11,12]}
print([v for k in ('A','A') for v in g[k]])
