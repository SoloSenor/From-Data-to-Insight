from io import StringIO
import pandas as pd
x = pd.read_csv(StringIO('id,n\na,0\nb,\n'), dtype={'n': 'Int64'})
print(x['n'].tolist(), str(x['n'].dtype))
