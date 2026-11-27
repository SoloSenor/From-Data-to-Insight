import pandas as pd
train = pd.Series([2.0, 4.0, None])
test = pd.Series([100.0])
print(pd.concat([train, test]).median())
