from statistics import mean
a,b = [1,1,1],[5]
print(mean(a+b),mean([mean(a),mean(b)]))
