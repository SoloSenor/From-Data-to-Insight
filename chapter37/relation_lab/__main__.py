import argparse
from .core import run


def main():
    p = argparse.ArgumentParser(description='Analyze a synthetic batch relationship.')
    p.add_argument('data')
    p.add_argument('--out-dir', required=True)
    a = p.parse_args()
    try:
        r = run(a.data,a.out_dir)
    except (ValueError,OSError) as exc:
        p.error(str(exc))
    print(f"Pooled slope: {r['pooled_beta'][1]:.3f}")
    print(f"Adjusted slope: {r['adjusted_beta'][1]:.3f}")


if __name__ == '__main__':
    main()
