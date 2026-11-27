"""Generate the capstone evidence and chart."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from .core import analyze


def main():
    parser = argparse.ArgumentParser(description='Run the synthetic capstone.')
    parser.add_argument('--data', type=Path, default=Path('data/inspection.csv'))
    parser.add_argument('--plan', type=Path, default=Path('data/plan.json'))
    parser.add_argument('--out-dir', type=Path, required=True)
    args = parser.parse_args()
    r = analyze(args.data, args.plan)
    args.out_dir.mkdir(parents=True, exist_ok=False)
    p, s, d = r['primary'], r['sensitivity'], r['decision']
    content = json.dumps(r, indent=2, allow_nan=False) + '\n'
    (args.out_dir / 'report.json').write_text(content, encoding='ascii')
    fig, ax = plt.subplots(figsize=(7.2, 3.3), layout='constrained')
    for i, (point, (lo, hi)) in enumerate([
            (p['fixed_mix_change_pp'], p['fixed_change_interval_pp']),
            (s['stress_change_pp'], s['stress_interval_pp'])]):
        ax.hlines(i, lo, hi, color='#285572', linewidth=2)
        ax.scatter(point, i, color='#285572', zorder=3)
    ax.axvline(0, color='0.45', linewidth=1, label='No difference')
    ax.axvline(d['cutoff_pp'], color='#af4f21', linestyle='--', label='Pilot review cutoff')
    ax.set(yticks=[0, 1], yticklabels=['Primary', 'Stress scenario'], ylim=(-0.6, 1.65),
           xlabel='Change in rechecks (percentage points)', title='Synthetic capstone')
    ax.legend(loc='upper left')
    fig.savefig(args.out_dir / 'preview.png', dpi=150)
    plt.close(fig)
    print(f"raw_pp {p['crude_change_pp']:+.2f}")
    print(f"fixed_pp {p['fixed_mix_change_pp']:+.2f}")
    print(f"stress_pp {s['stress_change_pp']:+.2f}")
    print(d['recommendation'])


if __name__ == '__main__':
    main()
