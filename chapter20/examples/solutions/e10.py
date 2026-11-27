import pandas as pd
ref = pd.Series(['001', '002', '003'])
print(ref[~ref.isin(['001', '002'])].tolist())
