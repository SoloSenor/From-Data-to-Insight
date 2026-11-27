from statistics import median
x = [8, 8, 8, 8, 11]
mad = median(abs(v - median(x)) for v in x)
print('undefined' if mad == 0 else mad)
