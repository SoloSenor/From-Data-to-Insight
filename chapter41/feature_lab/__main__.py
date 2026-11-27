import argparse
from .core import run


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('data')
    parser.add_argument('--out-dir', default='report-run')
    args = parser.parse_args()
    report = run(args.data, args.out_dir)
    print(f"Winner: {report['winner']}")
    print(f"Test MAE: {report['test_mae']:.3f}")
    print(f"Baseline MAE: {report['test_baseline_mae']:.3f}")


if __name__ == '__main__':
    main()
