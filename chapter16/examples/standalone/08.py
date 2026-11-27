import pandas as pd

df = pd.DataFrame({'level': [1, 1, 1, 2, 2, 2],
                   'y': [9, 10, 11, 7, 10, 13]})
for key, s in df.groupby('level')['y']:
    print(key, s.mean(), s.max() - s.min())
