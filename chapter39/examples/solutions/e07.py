from statistics import mean
errors = [[2,4],[8]]
print(mean(mean(e) for e in errors))
