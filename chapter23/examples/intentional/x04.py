from contextlib import closing
import sqlite3
with closing(sqlite3.connect(':memory:')) as c:
    sql = 'WITH t(n) AS (VALUES (NULL)) '
    print(c.execute(sql + 'SELECT COUNT(*) FROM t WHERE n = NULL')
           .fetchone()[0])
