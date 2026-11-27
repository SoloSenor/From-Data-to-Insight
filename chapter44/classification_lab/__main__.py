"""Run the chapter 44 classification audit."""
import argparse
from .core import export


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    parser.add_argument('--out-dir', default='outputs')
    args = parser.parse_args()
    report = export(args.input, args.out_dir)
    print(f"Selected threshold: {report['selected_threshold']:.2f}")
    for k, m in report['test'].items():
        print(f"{k}: cost={m['cost']}, alerts={m['alerts']}, missed={m['fn']}")


if __name__ == '__main__':
    main()
