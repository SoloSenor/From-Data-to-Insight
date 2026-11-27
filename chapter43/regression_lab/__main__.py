"""Generate the chapter 43 regression audit."""
import argparse
from .core import export


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    parser.add_argument('--out-dir', default='outputs')
    args = parser.parse_args()
    report = export(args.input, args.out_dir)
    print(f"Selected: {report['selected']}")
    print(f"Test MAE: {report['test']['all']['mae']:.3f}")
    print(f"Baseline MAE: {report['baseline_test']['all']['mae']:.3f}")


if __name__ == '__main__':
    main()
