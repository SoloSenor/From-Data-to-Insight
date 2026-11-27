from contextlib import closing
import sqlite3
with closing(sqlite3.connect(':memory:')) as c:
    print(c.execute('SELECT ? WHERE ? > 0', ('L1', 12)).fetchall())
