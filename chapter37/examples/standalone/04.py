from relation_lab.core import correlation
x = [-2,-1,0,1,2]
y = [t*t for t in x]
print(correlation(x,y),correlation(x,y,'spearman'))
