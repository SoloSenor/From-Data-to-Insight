from io import StringIO
import pandas as pd
x = pd.read_csv(StringIO('site\n001\n002\n'), dtype={'site': 'string'})
print(x['site'].tolist())
