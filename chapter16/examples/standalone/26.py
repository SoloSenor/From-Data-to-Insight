from sales_rel.source import read_orders

df = read_orders('data/orders.csv')
print('orders:', len(df))
print('missing discount:', df['discount_pct'].isna().sum())
print('missing net:', df['net_total'].isna().sum())
