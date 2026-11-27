import pandas as pd
import plotly.express as px
x = pd.DataFrame({'month': ['2024-01', '2024-02'], 'strength_n': [296, None]})
f = px.line(x, x='month', y='strength_n', markers=True)
print(f.data[0].type, f.layout.yaxis.title.text)
