import pandas as pd

df = pd.DataFrame({'x': [1, 1, 1, 2, 2], 'y': [4, 4, 5, 5, 5]})
counts = df.value_counts(sort=False)
print('rows and locations:', len(df), len(counts))
for (x, y), n in counts.items():
    print(x, y, n)
