"""Command-line entry point for the estimation lab."""
import argparse
from pathlib import Path

from .core import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--out-dir', type=Path, default=Path('report-run'))
    parser.add_argument('--seed', type=int, default=31)
    args = parser.parse_args()
    try:
        report = run(args.csv, args.out_dir, args.seed)
    except (OSError, ValueError) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print(f"Scenarios written: {len(report['scenarios'])}")


if __name__ == '__main__':
    main()
