import pandas as pd

df = pd.DataFrame({'g': list('AAABBB'), 'x': [1, 2, 3, 7, 8, 9],
                   'y': [5, 4, 3, 12, 11, 10]})
xy = df[['x', 'y']]
centered = xy - df.groupby('g')[['x', 'y']].transform('mean')
print(f"raw: {xy['x'].corr(xy['y']):.3f}")
print(f"centered: {centered['x'].corr(centered['y']):.3f}")
