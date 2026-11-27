import pandas as pd
from sales_rel.metrics import describe_pairs, number

df = pd.DataFrame({'discount_pct': [1, 2, 3, None, 5],
                   'net_total': [9, 7, None, 8, 4]})
out = describe_pairs(df)
print('coverage:', out['pairs'], '/', len(df))
print('recorded net totals:', df['net_total'].count())
print('pearson:', number(out['pearson'], 3))
