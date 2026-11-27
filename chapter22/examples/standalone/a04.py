from io import StringIO
import pandas as pd
raw = 'id;note\n1;"part A; part B\nchecked"\n'
x = pd.read_csv(StringIO(raw), sep=';')
print(repr(x.at[0, 'note']))
