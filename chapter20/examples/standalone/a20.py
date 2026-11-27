import pandas as pd
a = pd.DataFrame({'kg': [4]})
b = pd.DataFrame({'mass': [8]})
x = pd.concat([a, b], ignore_index=True)
print(x.isna().sum().to_dict())
