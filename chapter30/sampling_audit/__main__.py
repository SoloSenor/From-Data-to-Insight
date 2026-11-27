"""Run the synthetic sampling audit."""
import argparse
import csv
import json
from pathlib import Path

from .core import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--seed', type=int, default=30)
    args = parser.parse_args()
    try:
        result = run(args.data, args.out_dir, args.seed)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
