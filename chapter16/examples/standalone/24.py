from sales_rel.metrics import complete_pairs
from sales_rel.source import read_orders

pairs = complete_pairs(read_orders('data/orders.csv'))
span = pairs.groupby('channel')['discount_pct'].agg(['min', 'max'])
for name, row in span.iterrows():
    print(name, int(row['min']), int(row['max']))
print('range overlap:', span['min'].max() <= span['max'].min())
