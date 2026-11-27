import argparse
import json
import csv

from .core import build


def main():
    parser = argparse.ArgumentParser(description='Explore synthetic pellet batch data')
    parser.add_argument('data')
    parser.add_argument('--out-dir', required=True)
    args = parser.parse_args()
    try:
        result = build(args.data, args.out_dir)
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, f'Input/output error: {exc}\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
