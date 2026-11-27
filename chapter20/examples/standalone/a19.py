import pandas as pd
a = pd.DataFrame({'kg': [4]}).assign(month='Jan')
b = pd.DataFrame({'kg': [8]}).assign(month='Feb')
x = pd.concat([a, b], ignore_index=True)
print(list(zip(x['month'], x['kg'])))
