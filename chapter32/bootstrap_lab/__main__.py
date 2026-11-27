"""Command-line entry point for the bootstrap lab."""
import argparse
from pathlib import Path

from .core import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--out-dir', type=Path, default=Path('report-run'))
    parser.add_argument('--seed', type=int, default=32)
    parser.add_argument('--reps', type=int, default=10000)
    args = parser.parse_args()
    try:
        report = run(args.csv, args.out_dir, reps=args.reps, seed=args.seed)
    except (OSError, ValueError) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print(f"Methods written: {len(report['methods'])}")


if __name__ == '__main__':
    main()
