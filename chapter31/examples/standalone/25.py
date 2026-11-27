from estimation_lab.core import t_interval
x = [8, 10, 12, 14, 11]
lo, hi = t_interval(x)
print([v for v in x if not lo <= v <= hi])
