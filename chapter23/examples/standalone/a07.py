from contextlib import closing
import sqlite3
with closing(sqlite3.connect(':memory:')) as c:
    sql = '''WITH t(g, n) AS (VALUES ('A', 1), ('B', 2), ('A', 3))
             SELECT g, SUM(n) FROM t GROUP BY g HAVING COUNT(*) > 1'''
    print(c.execute(sql).fetchall())
