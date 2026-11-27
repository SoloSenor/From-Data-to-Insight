from pathlib import Path
from tempfile import TemporaryDirectory
from source_audit.core import build
with TemporaryDirectory() as d:
    q = build('data', Path(d) / 'out')
    print(list(q['batch_result_states'].values()))
