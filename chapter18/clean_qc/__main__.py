"""Run from the chapter root: python -m clean_qc INPUT --out-dir OUTPUT."""
import argparse
import csv
import sys

from .core import publish


def main(argv=None):
    parser = argparse.ArgumentParser(description='Normalize laboratory data without imputation.')
    parser.add_argument('input', help='Source UTF-8 CSV')
    parser.add_argument('--out-dir', required=True, help='New output directory under an existing parent')
    args = parser.parse_args(argv)
    try:
        result = publish(args.input, args.out_dir)
    except (OSError, ValueError, csv.Error) as exc:
        print(f'Cleaning failed: {exc}', file=sys.stderr)
        return 2
    print(result)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
