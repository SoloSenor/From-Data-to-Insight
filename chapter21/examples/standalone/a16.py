import jdatetime
x = [jdatetime.date(1403, 1, 1), jdatetime.date(1404, 1, 1)]
print(len({d.month for d in x}), len({(d.year, d.month) for d in x}))
