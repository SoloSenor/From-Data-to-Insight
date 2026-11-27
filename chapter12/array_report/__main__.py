"""Run the chapter's NumPy report from the command line."""
import argparse
from pathlib import Path
import sys
from .errors import DataContractError
from .reporting import format_report, run_report


def main(argv=None):
    parser = argparse.ArgumentParser(description='Summarize sample orders.')
    default = Path(__file__).resolve().parents[1] / 'data' / 'orders.csv'
    parser.add_argument('path', nargs='?', type=Path, default=default)
    args = parser.parse_args(argv)
    try:
        report = run_report(args.path)
    except DataContractError as exc:
        print(f'Data error: {exc}', file=sys.stderr)
        return 2
    except OSError:
        print('Input file unavailable.', file=sys.stderr)
        return 2
    print(format_report(report))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
