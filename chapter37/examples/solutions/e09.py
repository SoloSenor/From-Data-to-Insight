from relation_lab.core import fit
r = fit([[1,1],[1,2],[1,3],[1,4]],[4,5,9,8])
print(abs(sum(r['residual'])) < 1e-10)
