import argparse
from .core import run

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('data')
    parser.add_argument('--out-dir', default='report-run')
    args = parser.parse_args()
    r = run(args.data,args.out_dir)
    for name, value in r['mae'].items():
        print(f'{name} MAE: {value:.3f}')
