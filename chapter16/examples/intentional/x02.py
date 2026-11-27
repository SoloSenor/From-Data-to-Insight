from sales_rel.source import read_orders

print(read_orders('data/orders.csv')['amount'])
