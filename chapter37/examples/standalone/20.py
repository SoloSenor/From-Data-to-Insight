from relation_lab.core import fit
x = [[1,0],[1,1],[1,2],[1,3],[1,10]]
y = [2,3,4,6,-5]
print(round(fit(x,y)['beta'][1],3))
print(round(fit(x[:-1],y[:-1])['beta'][1],3))
