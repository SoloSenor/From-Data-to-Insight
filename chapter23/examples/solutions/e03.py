from contextlib import closing
from pathlib import Path
import sqlite3
with closing(sqlite3.connect(':memory:')) as c:
    c.executescript(Path('data/batches.sql').read_text())
    print(c.execute('SELECT line_id FROM lines WHERE zone = ?',
                    ('south',)).fetchall())
