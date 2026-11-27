from relation_lab.core import fit
r = fit([[1,0],[1,1],[1,2],[1,10]],[2,3,3,8])
print(round(sum(r['hat']),3),int(r['hat'].argmax()))
