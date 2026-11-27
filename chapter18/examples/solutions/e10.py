import pandas as pd
train = pd.Series([4.0, 6.0, None])
test = pd.Series([30.0, None])
print(test.fillna(train.median()).tolist())
print(test.isna().tolist())
