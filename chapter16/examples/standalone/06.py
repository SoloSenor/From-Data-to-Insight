import pandas as pd
from sales_rel.charts import new_figure, save_chart

x = pd.Series([-3, -2, -1, 0, 1, 2, 3])
y = x ** 2
fig = new_figure()
ax = fig.subplots()
ax.scatter(x, y)
ax.set(xlabel='x', ylabel='y', title='U shape | y = x squared')
print(f'pearson: {x.corr(y):.3f}')
_ = save_chart(fig, 'outputs/examples/06-u-shape.png')
