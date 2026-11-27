from pathlib import Path
from tempfile import TemporaryDirectory
from format_audit.core import build
with TemporaryDirectory() as d:
    trace = build('data', Path(d) / 'out')
    print(trace['batch_rows'], trace['sample_rows'])
    print(trace['measured_rows'], trace['known_mass_10g'])
