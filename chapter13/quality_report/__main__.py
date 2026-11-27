"""Print a quality report for a CSV file."""
import argparse
from pathlib import Path
import sys

from quality_report.reporting import DataError, make_report


def main(argv=None):
    parser = argparse.ArgumentParser(description='Summarize probe readings.')
    parser.add_argument('csv_path', nargs='?', default='data/readings.csv', type=Path)
    args = parser.parse_args(argv)
    try:
        print(make_report(args.csv_path))
    except OSError:
        print('Error: cannot read input file', file=sys.stderr)
        return 1
    except DataError as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
