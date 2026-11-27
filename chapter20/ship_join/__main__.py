"""Reconcile synthetic shipment batches into a new output directory."""
import argparse
import csv
from pathlib import Path

from .core import load


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data_dir', type=Path)
    parser.add_argument('--out-dir', type=Path, required=True)
    args = parser.parse_args()
    try:
        files = load(args.data_dir)
        args.out_dir.mkdir(exist_ok=False)
        for name, text in files.items():
            (args.out_dir / name).write_bytes(text.encode('ascii'))
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print(files['report.txt'], end='')


if __name__ == '__main__':
    main()
