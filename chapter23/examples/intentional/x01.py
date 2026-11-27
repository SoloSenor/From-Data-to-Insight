from contextlib import closing
import sqlite3
with closing(sqlite3.connect(':memory:')) as c:
    c.execute('SELECT * FROM absent')
