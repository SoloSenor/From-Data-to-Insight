from plotly import graph_objects as go
f = go.Figure(go.Bar(x=['A', 'B'], y=[4, -3]))
f.add_hline(y=0)
print(f.layout.shapes[0].y0, tuple(f.data[0].y))
