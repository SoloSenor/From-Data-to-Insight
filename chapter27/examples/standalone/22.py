from pathlib import Path
from tempfile import TemporaryDirectory
from plotly import graph_objects as go
with TemporaryDirectory() as d:
    p = Path(d) / 'demo.html'
    go.Figure(go.Bar(y=[2, 3])).write_html(p, include_plotlyjs=True)
    s = p.read_text(encoding='utf-8')
    print(p.exists(), 'Plotly.newPlot' in s)
