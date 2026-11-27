"""Build the synthetic exploratory report from the command line."""
import argparse
import csv
import json
from pathlib import Path

from .core import build


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data_dir', type=Path)
    parser.add_argument('--out-dir', type=Path, required=True)
    args = parser.parse_args()
    try:
        result = build(args.data_dir, args.out_dir)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f'Report failed: {ascii(str(exc))[1:-1]}\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
