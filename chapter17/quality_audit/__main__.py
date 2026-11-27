"""Run a reproducible audit at an explicit UTC cutoff."""
import argparse

from .report import publish
from .rules import parse_utc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--out-dir', required=True)
    parser.add_argument('--as-of', required=True)
    args = parser.parse_args()
    try:
        report = publish(args.source, args.out_dir, parse_utc(args.as_of))
    except (OSError, ValueError) as exc:
        message = str(exc).encode('ascii', 'backslashreplace').decode('ascii')
        parser.exit(2, f'Error: {message}\n')
    print(report)


if __name__ == '__main__':
    main()
