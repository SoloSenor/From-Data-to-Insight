from io import StringIO
import pandas as pd
x = pd.read_csv(StringIO('k\n001\n'), dtype={'k': 'string'})
print(x.loc[0, 'k'])
