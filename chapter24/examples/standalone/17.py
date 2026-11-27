from pathlib import Path
from tempfile import TemporaryDirectory
from eda_audit.core import read_data, render_plot
with TemporaryDirectory() as folder:
    out = Path(folder) / 'moisture-strength.png'
    render_plot(read_data('data/pellets.csv'), out)
    print(out.name, out.read_bytes().startswith(b'\x89PNG\r\n\x1a\n'))
