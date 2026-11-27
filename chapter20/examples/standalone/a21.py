import pandas as pd
a = pd.DataFrame({'shipment': ['T1']})
x = pd.concat([a, a], ignore_index=True)
print(x.index.is_unique, x['shipment'].is_unique)
