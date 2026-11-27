from statistics import mean
g = [[2,2],[8,8,8,8]]
print(mean(map(mean,g)), mean([v for b in g for v in b]))
