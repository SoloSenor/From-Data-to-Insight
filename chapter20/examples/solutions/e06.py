import pandas as pd
a = pd.DataFrame({'source': ['A', 'A']})
b = pd.DataFrame({'source': ['B']})
print(pd.concat([a, b])['source'].value_counts().to_dict())
