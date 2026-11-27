from sales_rel.charts import new_figure, save_chart

fig = new_figure()
ax = fig.subplots()
x, y = [2, 4, 8, 12, 14], [48, 55, 51, 71, 76]
ax.scatter(x, y, color='#006698')
ax.set(xlabel='Discount (%)', ylabel='Net total (CU)',
       title='One dot per order')
print('points:', len(ax.collections[0].get_offsets()))
_ = save_chart(fig, 'outputs/examples/01-scatter.png')
