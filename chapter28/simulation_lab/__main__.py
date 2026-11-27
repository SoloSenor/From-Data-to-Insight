"""Run the synthetic simulation report."""
import argparse
import json
from pathlib import Path

from .core import compare


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenarios', type=Path)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--seed', type=int, default=2024)
    parser.add_argument('--throws', type=int, default=4)
    args = parser.parse_args()
    try:
        result = compare(args.scenarios, args.out_dir, args.seed, args.throws)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
