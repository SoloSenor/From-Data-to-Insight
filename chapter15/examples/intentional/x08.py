import pandas as pd

n = pd.Series([10, 0])
rate = pd.Series([8, 0]).div(n.where(n.gt(0)))
print(f'{rate.fillna(0).mean():.0%}')
