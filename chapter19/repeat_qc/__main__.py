"""Run the audit into a new directory."""
import argparse
import csv
from pathlib import Path

from .core import render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--out-dir', required=True, type=Path)
    args = parser.parse_args()
    try:
        files = render(args.input.read_bytes())
        args.out_dir.mkdir(exist_ok=False)
        for name, text in files.items():
            (args.out_dir / name).write_bytes(text.encode('ascii'))
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print(files['report.txt'], end='')


if __name__ == '__main__':
    main()
