from contextlib import closing
from pathlib import Path
import sqlite3
import pandas as pd
with closing(sqlite3.connect(':memory:')) as c:
    c.executescript(Path('data/batches.sql').read_text())
    sql = 'SELECT batch_id FROM batches ORDER BY batch_id'
    print([len(x) for x in pd.read_sql_query(sql, c, chunksize=2)])
