import io
import json
from pathlib import Path
import runpy
import sys
from contextlib import redirect_stdout

import nbformat
from nbclient import NotebookClient


def main():
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    path = root / 'notebooks/44-classification.ipynb'
    original = path.read_bytes()
    nb = nbformat.read(path, as_version=4)
    NotebookClient(nb, timeout=90, kernel_name='python3',
                   resources={'metadata': {'path': str(root)}}).execute()
    count = 0
    for cell in nb.cells:
        if 'expected_stdout' not in cell.metadata:
            continue
        count += 1
        actual = ''.join(o.text for o in cell.outputs if o.output_type == 'stream' and o.name == 'stdout')
        expected = cell.metadata.expected_stdout
        if actual != expected:
            raise RuntimeError((count, expected, actual))
        stream = io.StringIO()
        with redirect_stdout(stream):
            runpy.run_module(f'examples.standalone.{count:02}', run_name='__main__')
        if stream.getvalue() != expected:
            raise RuntimeError((count, expected, stream.getvalue()))
    if count != 30 or path.read_bytes() != original:
        raise RuntimeError('Unexpected example count or notebook change')
    print(json.dumps(dict(status='PASS', notebook_cells=count, standalone_modules=count)))


if __name__ == '__main__':
    main()
