"""Execute teaching cells in a fresh kernel, and match stdout to the catalog."""
import json
from pathlib import Path
import sys

import nbclient
import nbformat
from jupyter_client.kernelspec import KernelSpecManager

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / 'notebooks/31-sampling-distribution-estimation.ipynb'


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    catalog = json.loads((ROOT / 'examples/catalog.json').read_text(encoding='utf-8'))
    original = PATH.read_bytes()
    nb = nbformat.read(PATH, as_version=4)
    inputs = [cell for cell in nb.cells if cell.cell_type == 'code']
    require(len(inputs) == 31 and len(catalog['examples']) == 30, 'Unexpected cell count')
    for cell in inputs:
        require(cell.source.isascii(), 'Found non-ASCII code')
        require(not cell.outputs and cell.execution_count is None, 'Stored execution output')
    client = nbclient.NotebookClient(nb, timeout=60, kernel_name='python3',
                                     resources={'metadata': {'path': str(PATH.parent)}})
    client.execute()
    for cell in inputs:
        require(cell.execution_count is not None, 'Cell did not run')
        require(all(o.output_type == 'stream' and o.name == 'stdout'
                    and o.text.isascii() for o in cell.outputs), 'Wrong output type')
    setup = ''.join(o.text for o in inputs[0].outputs).strip()
    require(setup == 'numpy 1.26.4', 'Unexpected NumPy version')
    matched = 0
    for cell, item in zip(inputs[1:], catalog['examples']):
        require(cell.metadata.example_id == item['id'], 'Example ID mismatch')
        require(cell.source.rstrip() == (ROOT / item['file']).read_text().rstrip(),
                'Example source mismatch')
        require(''.join(o.text for o in cell.outputs) == item['stdout'],
                f"Output mismatch: {item['id']}")
        matched += 1
    require(PATH.read_bytes() == original, 'Published notebook changed')
    print(json.dumps({'status': 'PASS', 'matched_teaching_cells': matched,
                      'setup_output': setup, 'launcher_python': sys.version.split()[0],
                      'kernel': 'python3',
                      'kernel_argv': KernelSpecManager().get_kernel_spec('python3').argv,
                      'nbclient': nbclient.__version__, 'nbformat': nbformat.__version__,
                      'published_notebook_unchanged': True}, indent=2))


if __name__ == '__main__':
    main()
