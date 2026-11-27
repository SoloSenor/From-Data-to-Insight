"""Write the chapter's reference report, labels, and PCA plot."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from .core import load, study


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--out-dir', type=Path, required=True)
    args = parser.parse_args()
    report, coords, labels = study(load(args.input))
    out = args.out_dir
    out.mkdir(parents=True, exist_ok=True)
    (out/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='ascii')
    with (out/'assignments.csv').open('w', newline='', encoding='ascii') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['day', 'pc1', 'pc2', 'raw_cluster', 'scaled_cluster', 'pca2_cluster'])
        writer.writerows([day, *(f'{v:.8f}' for v in point), *group]
                         for day, (point, group) in enumerate(zip(coords, labels), 421))
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.3), layout='constrained', sharex=True, sharey=True)
    for plot, idx, title in zip(ax, (1, 2), ('Scaled 4D K-means', 'PCA 2D K-means')):
        for group in sorted(set(labels[:, idx])):
            points = coords[labels[:, idx] == group]
            plot.scatter(*points.T, s=15, alpha=0.78, label=f'ID {group}')
        plot.set(title=title, xlabel='PC1')
        plot.legend(fontsize=7, loc='best')
    ax[0].set_ylabel('PC2')
    fig.suptitle('Synthetic forward window; colors are local to each panel')
    fig.savefig(out/'preview.png', dpi=145)
    plt.close(fig)
    print(f"Selected k: {report['selected_k']}")
    for name, value in report['forward_silhouette_in_scaled_4d'].items():
        print(f'{name}: {value:.3f}' if value is not None else f'{name}: undefined')


if __name__ == '__main__':
    main()
