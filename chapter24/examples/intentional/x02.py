from pathlib import Path
from eda_audit.core import parse_data
raw = Path('data/pellets.csv').read_bytes()
parse_data(raw + raw.splitlines()[1] + b'\n')
