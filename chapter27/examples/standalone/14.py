from plotly import graph_objects as go
f = go.Figure(go.Bar(x=['A', 'B'], y=[4, -3]))
f.update_layout(yaxis_title='Change (N)')
print(f.layout.yaxis.title.text)
