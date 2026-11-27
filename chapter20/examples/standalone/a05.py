import pandas as pd
a = pd.DataFrame({'site': ['A']})
b = pd.DataFrame({'site': ['A', 'A'], 'shipment': ['T1', 'T2']})
print(a.merge(b, on='site', validate='one_to_many')['shipment'].tolist())
