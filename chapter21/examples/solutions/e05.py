import jdatetime
j = jdatetime.date(1404, 1, 1)
g = j.togregorian()
print(g.isoformat(), jdatetime.date.fromgregorian(date=g) == j)
