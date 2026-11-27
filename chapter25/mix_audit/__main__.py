import argparse
import csv
import json
from pathlib import Path
import sys

from .core import build


def main():
    parser = argparse.ArgumentParser(description='Compare observed and fixed shift mixes.')
    parser.add_argument('data', type=Path)
    parser.add_argument('--out-dir', type=Path, required=True)
    args = parser.parse_args()
    try:
        report = build(args.data, args.out_dir)
    except (OSError, ValueError, csv.Error) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
