import pandas as pd

df = pd.DataFrame({'g': list('AAABBB'),
                   'x': [1, 2, 3, 7, 8, 9],
                   'y': [5, 4, 3, 12, 11, 10]})
print(f"ALL: {df['x'].corr(df['y']):.3f}")
for name, g in df.groupby('g'):
    print(f"{name}: {g['x'].corr(g['y']):.3f}")
