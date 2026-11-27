y = [1,4,7]
for p in ([2,4,6],[1,4,7]):
    print(sum((a-b)**2 for a,b in zip(y,p)))
