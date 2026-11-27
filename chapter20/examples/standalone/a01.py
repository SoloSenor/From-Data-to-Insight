import pandas as pd
x = pd.DataFrame({'shipment': ['T1', 'T2'], 'site': ['001', '001']})
print(x['shipment'].is_unique, x['site'].is_unique)
