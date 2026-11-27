"""Run the synthetic ensemble study and write reproducible artifacts."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import precision_recall_curve

from .core import study


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--out-dir', type=Path, required=True)
    args = parser.parse_args()
    report, names, rows = study(args.input)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / 'report.json').write_text(json.dumps(report, indent=2) + '\n', encoding='ascii')
    with (args.out_dir / 'predictions.csv').open('w', newline='', encoding='ascii') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(['day', 'event', *names])
        writer.writerows(rows)
    fig, ax = plt.subplots(figsize=(6.8, 3.4), layout='constrained')
    array = np.asarray(rows)
    for i, name in enumerate(names, 2):
        precision, recall, _ = precision_recall_curve(array[:, 1], array[:, i])
        ax.step(recall, precision, where='post', label=name)
    ax.axhline(report['prevalence']['test'], color='0.45', linestyle=':', label='Test prevalence')
    ax.set(xlabel='Recall', ylabel='Precision', title='Synthetic test precision-recall')
    ax.legend()
    fig.savefig(args.out_dir / 'preview.png', dpi=145)
    plt.close(fig)
    print('Selected:', report['selected'])
    for name in names:
        print(f"{name} test AP: {report['test'][name]['ap']:.3f}")


if __name__ == '__main__':
    main()
