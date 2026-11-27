from sales_rel.source import read_orders

for channel, g in read_orders('data/orders.csv').groupby('channel'):
    amounts = g['net_total'].dropna()
    print(f'{channel}: {(amounts >= 50).sum()} / {len(amounts)}')
