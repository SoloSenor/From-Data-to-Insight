from contextlib import closing
import sqlite3
with closing(sqlite3.connect(':memory:')) as c:
    print(c.execute('SELECT 2 + 3').fetchone()[0])
