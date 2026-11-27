from sales_rel.charts import distribution_chart, save_chart
from sales_rel.source import read_orders

frame = read_orders('data/orders.csv')
fig = distribution_chart(frame)
print('point counts:', [len(a.get_offsets())
                        for a in fig.axes[0].collections])
_ = save_chart(fig, 'outputs/sales-distributions.png')
