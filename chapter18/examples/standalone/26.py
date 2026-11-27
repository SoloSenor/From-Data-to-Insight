import pandas as pd
train = pd.Series([2.0, 4.0, None])
test = pd.Series([100.0, None])
median = train.median()
print('train median:', median)
print('test transformed:', test.fillna(median).tolist())
print('leaky median:', pd.concat([train, test]).median())
