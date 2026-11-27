from io import StringIO
import pandas as pd
x = pd.read_csv(StringIO('id\nNA\n'))
print(pd.isna(x.at[0, 'id']))
