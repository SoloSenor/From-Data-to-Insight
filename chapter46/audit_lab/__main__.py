"""Write the audit report, row-level predictions, and evidence plot."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .core import study


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--out-dir', required=True, type=Path)
    args = parser.parse_args()
    r, rows = study(args.input)
    out = args.out_dir
    out.mkdir(parents=True, exist_ok=True)
    (out/'report.json').write_text(json.dumps(r, indent=2, allow_nan=False)+'\n', encoding='ascii')
    with (out/'predictions.csv').open('w', encoding='ascii', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['day', 'group', 'event', 'probability', 'prediction'])
        writer.writerows(rows)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(8.2, 3.1), layout='constrained')
    data = r['permutation']
    ax.barh(list(data), [v['mean'] for v in data.values()], color='#2d7189')
    ax.axvline(0, color='0.3', linewidth=0.8)
    ax.invert_yaxis()
    ax.set(xlabel='Mean AP drop', title='Permutation audit')
    for g, d in r['groups'].items():
        if d['fnr'] is not None:
            bx.bar(g, d['fnr'], color='#b46a47')
            bx.text(g, d['fnr'] + 0.03, f"{d['fn']}/{d['positives']}", ha='center')
        else:
            bx.text(g, 0.03, 'N/A', ha='center')
    bx.set(ylim=(0, 1.13), ylabel='False negative rate', title='Misses / observed positives')
    fig.savefig(out/'preview.png', dpi=145)
    plt.close(fig)
    print(f"Audit AP: {r['audit_ap']:.3f}")
    for g, d in r['groups'].items():
        print(f"{g}: missed={d['fn']}/{d['positives']}")


if __name__ == '__main__':
    main()
