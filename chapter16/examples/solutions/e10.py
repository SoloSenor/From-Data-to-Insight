from sales_rel.charts import facet_chart, save_chart
from sales_rel.source import read_orders

fig = facet_chart(read_orders('data/orders.csv'))
a, b = fig.axes
print(a.get_xlim() == b.get_xlim(), a.get_ylim() == b.get_ylim())
save_chart(fig, 'outputs/examples/e10-facets.png')
