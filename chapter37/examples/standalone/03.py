from relation_lab.core import correlation
x,y = [1,2,3,4,5], [1,2,4,8,32]
print(*(round(correlation(x,y,m),3) for m in ('pearson','spearman')))
