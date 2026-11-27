"""Check the example package from its root or another explicit directory."""
import argparse
from pathlib import Path
import sys

from .core import freeze, verify, verify_outputs


def main():
    parser = argparse.ArgumentParser(description='Manage a synthetic release inventory.')
    parser.add_argument('action', choices=('freeze', 'verify', 'verify-outputs'))
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--out-dir', type=Path)
    args = parser.parse_args()
    if (args.action == 'verify-outputs') != (args.out_dir is not None):
        parser.error('--out-dir is required only for verify-outputs')
    try:
        if args.action == 'freeze':
            freeze(args.root)
            errors = []
        elif args.action == 'verify':
            errors = verify(args.root)
        else:
            errors = verify_outputs(args.root, args.out_dir)
    except (ValueError, OSError) as exc:
        print(f'ERROR {exc}', file=sys.stderr)
        return 2
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print(f'OK {args.action}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
