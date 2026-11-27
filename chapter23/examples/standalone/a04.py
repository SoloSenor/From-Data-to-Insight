from contextlib import closing
import sqlite3
with closing(sqlite3.connect(':memory:')) as c:
    sql = '''WITH t(id, n) AS (VALUES ('b', 2), ('a', 2), ('c', 1))
             SELECT id FROM t ORDER BY n DESC, id LIMIT 2'''
    print(c.execute(sql).fetchall())
