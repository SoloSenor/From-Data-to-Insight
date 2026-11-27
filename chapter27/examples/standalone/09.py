from plotly import graph_objects as go
r = go.Scatter(x=[1, 2, 3], y=[296, None, 300], connectgaps=False)
print(list(r.y), r.connectgaps)
