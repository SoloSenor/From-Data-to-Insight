import argparse
import json
import sqlite3

from .core import SourceError, build


def main():
    parser = argparse.ArgumentParser(description='Audit synthetic SQL and API sources')
    parser.add_argument('data')
    parser.add_argument('--out-dir', required=True)
    args = parser.parse_args()
    try:
        result = build(args.data, args.out_dir)
    except (SourceError, ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(2, f'Input/output error: {exc}\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
