from plotly import graph_objects as go
f = go.Figure(go.Scatter(x=[1, 2], y=[3, 4], mode='lines+markers'))
print(len(f.data), f.data[0].mode)
