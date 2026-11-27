x = [1,2,3,4]
y = x[::-1]
print(sum(a==b for a,b in zip(x,y))/len(x))
