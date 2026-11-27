from sales_rel.charts import facet_chart, save_chart
from sales_rel.source import read_orders

fig = facet_chart(read_orders('data/orders.csv'))
a, b = fig.axes
print('shared x:', a.get_xlim() == b.get_xlim())
print('shared y:', a.get_ylim() == b.get_ylim())
_ = save_chart(fig, 'outputs/sales-facets.png')
