from io import StringIO
import pandas as pd
x = pd.read_csv(StringIO('id;mass\nNA;\n'), sep=';',
                keep_default_na=False, na_values={'mass': ['']})
print(x.at[0, 'id'], pd.isna(x.at[0, 'mass']))
