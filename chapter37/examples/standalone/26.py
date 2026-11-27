from relation_lab.core import fit
x = [-2,-1,0,1,2]
r = fit([[1,t,t*t] for t in x],[t*t for t in x])
print([0.0 if abs(v)<1e-9 else round(v,3) for v in r['beta']])
