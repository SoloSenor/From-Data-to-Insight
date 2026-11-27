import pandas as pd
x = pd.Timestamp('2024-12-30')
y = x.isocalendar()
print(x.year, y.year, y.week)
