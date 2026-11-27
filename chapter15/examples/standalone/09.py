import pandas as pd

df = pd.DataFrame({'shift': ['A', 'A', 'B', 'B'],
                   'tons': [10, None, 5, 9]})
out = df.groupby('shift', as_index=False).agg(
    rows=('tons', 'size'), valid=('tons', 'count'),
    avg_tons=('tons', 'mean'),
)
print(out.to_string(index=False))
