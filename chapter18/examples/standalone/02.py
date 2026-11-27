from io import StringIO
import pandas as pd
text = 'id,value\n001,N/A\n002,\n003,0\n'
df = pd.read_csv(StringIO(text), dtype=str, keep_default_na=False)
print(df.to_dict('records'))
