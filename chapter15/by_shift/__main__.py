"""Command-line entry point for the chapter project."""
import argparse
from pathlib import Path

from .metrics import make_report, render_report
from .source import read_batches


def main(argv=None):
    default = Path(__file__).resolve().parents[1] / 'data/batches.csv'
    parser = argparse.ArgumentParser(description='Summarize QC by shift')
    parser.add_argument('path', nargs='?', default=default, type=Path)
    parser.add_argument('--min-checked', type=int, default=120)
    args = parser.parse_args(argv)
    try:
        data = read_batches(args.path)
        report = make_report(data, args.min_checked)
    except (ValueError, OSError) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print(render_report(report))


if __name__ == '__main__':
    main()
