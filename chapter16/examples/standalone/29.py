from sales_rel.charts import make_charts
from sales_rel.source import read_orders

for path in make_charts(read_orders('data/orders.csv'), 'outputs'):
    print(path.name)
