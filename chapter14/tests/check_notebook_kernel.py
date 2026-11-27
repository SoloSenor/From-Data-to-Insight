"""Execute the chapter notebook in a fresh kernel and match its outputs."""
import json
from pathlib import Path
import sys

import nbclient
import nbformat
from jupyter_client.kernelspec import KernelSpecManager

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / 'notebooks/14-linear-algebra-simulation.ipynb'


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    catalog = json.loads((ROOT / 'examples/catalog.json').read_text())
    original = PATH.read_bytes()
    nb = nbformat.read(PATH, as_version=4)
    inputs = [cell for cell in nb.cells if cell.cell_type == 'code']
    for cell in inputs:
        require(cell.source.isascii(), 'Found non-ASCII code')
        require(not cell.outputs and cell.execution_count is None,
                'Stored output in published notebook')
    require(len(inputs) == 31, 'Unexpected number of code cells')
    require(len(catalog['examples']) == 30, 'Unexpected number of examples')
    client = nbclient.NotebookClient(nb, timeout=60, kernel_name='python3',
                                     resources={'metadata': {'path': str(PATH.parent)}})
    client.execute()
    matched = 0
    for cell in inputs:
        require(cell.execution_count is not None, 'Cell did not run')
        require(all(o.output_type == 'stream' and o.name == 'stdout'
                    and o.text.isascii() for o in cell.outputs), 'Wrong output type')
    setup = ''.join(o.text for o in inputs[0].outputs).strip()
    require(setup.startswith('NumPy '), 'Missing NumPy version in kernel')
    for cell, item in zip(inputs[1:], catalog['examples']):
        require(cell.metadata.example_id == item['id'], 'Example ID mismatch')
        require(cell.source.rstrip() == (ROOT / item['file']).read_text().rstrip(),
                'Example source mismatch')
        require(''.join(o.text for o in cell.outputs) == item['stdout'],
                f"Example output mismatch: {item['id']}")
        matched += 1
    require(PATH.read_bytes() == original, 'Notebook file was changed')
    print(json.dumps({'status': 'PASS', 'matched_teaching_cells': matched,
                      'setup_output': setup, 'launcher_python': sys.version.split()[0],
                      'kernel': 'python3',
                      'kernel_argv': KernelSpecManager().get_kernel_spec('python3').argv,
                      'nbclient': nbclient.__version__, 'nbformat': nbformat.__version__,
                      'published_notebook_unchanged': True}, indent=2))


if __name__ == '__main__':
    main()
