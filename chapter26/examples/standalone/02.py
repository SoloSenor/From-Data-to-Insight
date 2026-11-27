import pandas as pd
left, right = (pd.Period(v, freq='M') for v in ['2024-01', '2024-03'])
print(right.ordinal - left.ordinal, 'months')
