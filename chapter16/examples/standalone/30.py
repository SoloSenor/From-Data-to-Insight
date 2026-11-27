from sales_rel.metrics import make_report, render_report
from sales_rel.source import read_orders

print(render_report(make_report(read_orders('data/orders.csv'))))
