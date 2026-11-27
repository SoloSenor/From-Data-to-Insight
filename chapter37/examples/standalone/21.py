from relation_lab.core import fit
x = [[1,0],[1,1],[1,2],[1,3],[1,10]]
r = fit(x,[2,3,4,6,-5])
print(max(range(len(x)),key=lambda i:r['cook'][i]))
