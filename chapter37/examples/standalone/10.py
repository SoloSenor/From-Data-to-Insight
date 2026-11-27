x,y = [-1,0,1],[-2,1,1]
print(sum(a*b for a,b in zip(x,y))/sum(a*a for a in x))
