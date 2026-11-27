from sales_rel.charts import save_chart, scatter_chart
from sales_rel.source import read_orders

fig = scatter_chart(read_orders('data/orders.csv'))
print('channel series:', len(fig.axes[0].collections))
_ = save_chart(fig, 'outputs/sales-scatter.png')
