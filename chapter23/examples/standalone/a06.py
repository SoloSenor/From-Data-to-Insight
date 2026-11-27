from contextlib import closing
import sqlite3
with closing(sqlite3.connect(':memory:')) as c:
    sql = 'WITH t(n) AS (VALUES (0), (NULL), (12)) '
    print(c.execute(sql + 'SELECT COUNT(*), COUNT(n), SUM(n) FROM t')
           .fetchone())
