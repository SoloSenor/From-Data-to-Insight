from tempfile import TemporaryDirectory
from eda_audit.core import build
with TemporaryDirectory() as folder:
    try:
        build('data', folder)
    except FileExistsError:
        print('Existing destination kept')
