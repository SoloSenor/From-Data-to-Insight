"""Run with: python -m sales_rel data/orders.csv --out-dir outputs"""
import argparse
from pathlib import Path

from .charts import make_charts
from .metrics import make_report, render_report
from .source import read_orders


def main(argv=None):
    parser = argparse.ArgumentParser(description='Build a descriptive sales report.')
    parser.add_argument('csv', type=Path)
    parser.add_argument('--out-dir', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        frame = read_orders(args.csv)
        report = render_report(make_report(frame))
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / 'report.txt').write_text(report + '\n', encoding='ascii')
        make_charts(frame, args.out_dir)
    except (OSError, UnicodeError, ValueError) as exc:
        parser.exit(2, f'Error: {str(exc).encode("ascii", "backslashreplace").decode("ascii")}\n')
    print(report)


if __name__ == '__main__':
    main()
