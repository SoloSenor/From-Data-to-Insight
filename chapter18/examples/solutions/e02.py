import pandas as pd
from io import StringIO
item = pd.read_csv(StringIO('id,result\n001,N/A\n'), dtype=str, keep_default_na=False)
print(item.at[0, 'id'], item.at[0, 'result'])
