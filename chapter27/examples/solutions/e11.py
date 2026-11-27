import re
from plotly import graph_objects as go
from plotly.io import to_html
s = to_html(go.Figure(), include_plotlyjs=True)
print(len(re.findall(r'<script\b[^>]*\bsrc=', s, flags=re.I)))
