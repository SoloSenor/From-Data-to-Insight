import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from .core import load, study


def main():
    p = argparse.ArgumentParser(description='Report a synthetic rate comparison.')
    p.add_argument('input', type=Path)
    p.add_argument('--out-dir', type=Path, required=True)
    a = p.parse_args()
    r = study(load(a.input))
    a.out_dir.mkdir(parents=True, exist_ok=True)
    (a.out_dir/'report.json').write_text(json.dumps(r, indent=2, allow_nan=False)+'\n', encoding='ascii')
    fig, ax = plt.subplots(figsize=(7.2, 3.35), layout='constrained')
    for key, title, shape in [('crude_rates', 'Observed mix', 'o'),
                              ('fixed_mix_rates', 'Fixed baseline mix', 's')]:
        ax.plot(['Before', 'After'], [v*100 for v in r[key]], marker=shape, label=title)
    ax.set(ylabel='Rechecks (%)', ylim=(0, 35), title='Synthetic inspection example')
    ax.legend(loc='lower left')
    fig.savefig(a.out_dir/'preview.png', dpi=150)
    plt.close(fig)
    for key in ('crude_change_pp', 'fixed_mix_change_pp'):
        print(f'{key}: {r[key]:+.1f}')
    lo, hi = r['fixed_change_interval_pp']
    print(f'95% model interval (pp): [{lo:.1f}, {hi:.1f}]')


if __name__ == '__main__':
    main()
