import jdatetime
for month in (1, 2):
    print(jdatetime.date(1404, month, 1).togregorian().isoformat())
