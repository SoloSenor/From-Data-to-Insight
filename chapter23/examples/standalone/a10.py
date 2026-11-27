from contextlib import closing
import sqlite3
import pandas as pd
with closing(sqlite3.connect(':memory:')) as c:
    t = pd.read_sql_query('SELECT ? AS line_id', c, params=('L1',))
    print(t.at[0, 'line_id'])
