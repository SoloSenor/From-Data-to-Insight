import argparse
from .core import run


def main():
    p = argparse.ArgumentParser(description='Analyze a synthetic A/B experiment.')
    p.add_argument('data')
    p.add_argument('plan')
    p.add_argument('--out-dir', required=True)
    args = p.parse_args()
    try:
        report = run(args.data, args.plan, args.out_dir)
    except (ValueError, OSError) as exc:
        p.error(str(exc))
    print('Decision:', report['decision'])


if __name__ == '__main__':
    main()
