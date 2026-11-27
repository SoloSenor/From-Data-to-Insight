import json
from pathlib import Path
import subprocess
import sys

import nbformat
from nbclient import NotebookClient


def main():
    root = Path(__file__).resolve().parents[1]
    path = root / 'notebooks/50-capstone.ipynb'
    original = path.read_bytes()
    nb = nbformat.read(path, as_version=4)
    NotebookClient(nb, timeout=90, kernel_name='python3',
                   resources={'metadata': {'path': str(root)}}).execute()
    count = 0
    for cell in nb.cells:
        if cell.cell_type != 'code':
            continue
        count += 1
        expected = cell.metadata['expected_stdout']
        actual = ''.join(o.text for o in cell.outputs if o.output_type == 'stream' and o.name == 'stdout')
        p = subprocess.run([sys.executable, '-m', f'examples.standalone.{count:02}'],
                           cwd=root, capture_output=True, text=True, check=True)
        if actual != expected or p.stdout != expected or p.stderr:
            raise RuntimeError((count, expected, actual, p.stdout, p.stderr))
    if count != 8 or path.read_bytes() != original:
        raise RuntimeError('Unexpected example count or notebook change')
    print(json.dumps(dict(status='PASS', notebook_cells=count, standalone_modules=count)))


if __name__ == '__main__':
    main()
