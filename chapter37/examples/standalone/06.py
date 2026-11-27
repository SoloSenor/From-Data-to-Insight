from relation_lab.core import correlation
x,y = [1,2,3,5],[4,7,6,10]
print(round(correlation(x,y),4))
print(round(correlation([100*v+5 for v in x],y),4))
