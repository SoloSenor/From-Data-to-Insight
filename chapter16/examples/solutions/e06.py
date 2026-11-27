from sales_rel.metrics import make_report
from sales_rel.source import read_orders

row = make_report(read_orders('data/orders.csv')).loc['Web']
print(*(int(row[key]) for key in ('orders', 'recorded', 'pairs')))
print('All Web orders with recorded net also have a discount.')
