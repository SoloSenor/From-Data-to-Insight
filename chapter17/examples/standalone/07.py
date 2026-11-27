from io import StringIO
import pandas as pd

text = 'sample_id\n001\n010\n'
print(pd.read_csv(StringIO(text))['sample_id'].tolist())
print(pd.read_csv(StringIO(text), dtype=str)['sample_id'].tolist())
