from sales_rel.metrics import make_report
from sales_rel.source import read_orders

r = make_report(read_orders('data/orders.csv')).loc['ALL']
print('coverage:', int(r.orders), int(r.recorded), int(r.pairs))
