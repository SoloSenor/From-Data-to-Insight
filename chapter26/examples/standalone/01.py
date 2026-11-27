import pandas as pd
m = pd.Period('2024-02', freq='M')
print(m, m.days_in_month)
