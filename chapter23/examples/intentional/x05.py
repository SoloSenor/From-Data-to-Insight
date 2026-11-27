from contextlib import closing
from pathlib import Path
import sqlite3
with closing(sqlite3.connect(':memory:')) as c:
    c.executescript(Path('data/batches.sql').read_text())
    q = '''SELECT COUNT(*) FROM lines l LEFT JOIN batches b
           ON l.line_id = b.line_id WHERE l.line_id = 'L3' '''
    print(c.execute(q).fetchone()[0])
