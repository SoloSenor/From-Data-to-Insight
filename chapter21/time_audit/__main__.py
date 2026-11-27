"""Run the chapter 21 workshop from the command line."""
import argparse
import csv
from pathlib import Path
import sys

from .core import load


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input_dir', type=Path)
    p.add_argument('--out-dir', type=Path, required=True)
    args = p.parse_args()
    try:
        result = load(args.input_dir)
        args.out_dir.mkdir()
        for name, text in result.items():
            (args.out_dir / name).write_bytes(text.encode('ascii'))
    except (OSError, RuntimeError, ValueError, csv.Error) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 2
    print(result['report.txt'], end='')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
