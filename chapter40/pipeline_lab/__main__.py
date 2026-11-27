import argparse
from .core import run

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('data')
    p.add_argument('--out-dir',default='report-run')
    args=p.parse_args()
    r=run(args.data,args.out_dir)
    print(f"Test MAE: {r['test_mae']:.3f}")
    print(f"Baseline MAE: {r['test_baseline_mae']:.3f}")
