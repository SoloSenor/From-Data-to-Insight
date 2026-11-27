from pathlib import Path
from tempfile import TemporaryDirectory
from format_audit.core import build
with TemporaryDirectory() as d:
    trace = build('data', Path(d) / 'out')
    print(sorted(trace['input_sha256']))
    print(trace['mass_missing_rows'])
