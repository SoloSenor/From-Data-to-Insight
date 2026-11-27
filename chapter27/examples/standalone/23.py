from plotly import graph_objects as go
from plotly.io import to_html
s = to_html(go.Figure(go.Bar(y=[2])), full_html=False,
            include_plotlyjs=False, div_id='example-chart')
print('id="example-chart"' in s, '<html>' in s)
