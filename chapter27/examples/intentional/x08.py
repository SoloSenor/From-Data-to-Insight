from plotly import graph_objects as go
from plotly.io import to_html
s = to_html(go.Figure(), include_plotlyjs='cdn')
print(int('src="https://cdn.plot.ly/' in s))
