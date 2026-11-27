from relation_lab.core import fit
r = fit([[1,1],[1,2],[1,3],[1,4]],[4,6,8,10])
print([round(x,3) for x in r['beta']])
