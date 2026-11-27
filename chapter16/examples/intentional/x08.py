from sales_rel.metrics import make_report
from sales_rel.source import read_orders

r = make_report(read_orders('data/orders.csv'))
print(['positive' if r.loc['ALL', 'pearson'] > 0 else 'negative'] * 2)
