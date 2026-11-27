from argparse import ArgumentParser
from effect_lab.core import run


def main():
    parser = ArgumentParser(description='Analyze synthetic paired differences.')
    parser.add_argument('input')
    parser.add_argument('--out-dir', required=True)
    parser.add_argument('--margin', type=float, default=1.0)
    parser.add_argument('--alpha', type=float, default=.05)
    args = parser.parse_args()
    try:
        report = run(args.input, args.out_dir, margin=args.margin, alpha=args.alpha)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Scenarios: {len(report['scenarios'])}")


if __name__ == '__main__':
    main()
