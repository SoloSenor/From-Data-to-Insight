import pandas as pd
from sales_rel.metrics import describe_pairs, number

for x, y in [([2, 2, 2], [1, 2, 3]), ([1, 2], [9, 5])]:
    df = pd.DataFrame({'discount_pct': x, 'net_total': y})
    out = describe_pairs(df)
    print(out['pairs'], number(out['pearson']))
