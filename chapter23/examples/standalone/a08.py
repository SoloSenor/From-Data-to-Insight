from contextlib import closing
from pathlib import Path
import sqlite3
with closing(sqlite3.connect(':memory:')) as c:
    c.executescript(Path('data/batches.sql').read_text())
    sql = '''SELECT l.line_id, COUNT(b.batch_id)
             FROM lines l LEFT JOIN batches b ON l.line_id = b.line_id
             GROUP BY l.line_id ORDER BY l.line_id'''
    print(c.execute(sql).fetchall())
