from plotly import graph_objects as go
r = go.Scatter(hovertemplate='%{y:.1f} N<extra></extra>')
print(r.hovertemplate)
