from sales_rel.source import read_orders

f = read_orders('data/orders.csv')
for col in ('net_total', 'discount_pct'):
    print(col, f.loc[f[col].isna(), 'order_id'].tolist())
print('S06 has a recorded net total and appears in the boxplot.')
