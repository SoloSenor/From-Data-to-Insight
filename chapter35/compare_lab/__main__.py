from argparse import ArgumentParser
from compare_lab.core import run


def main():
    parser = ArgumentParser(description='Analyze synthetic comparison scenarios.')
    parser.add_argument('input')
    parser.add_argument('--out-dir', required=True)
    args = parser.parse_args()
    try:
        report = run(args.input, args.out_dir)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Scenarios: {len(report['scenarios'])}")


if __name__ == '__main__':
    main()
