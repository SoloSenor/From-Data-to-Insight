"""Run the chapter's reproducible scenario comparison."""
import argparse

from process_sim.model import SEED, make_report


def seed_value(value):
    try:
        seed = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError('seed must be a nonnegative integer') from None
    if seed < 0:
        raise argparse.ArgumentTypeError('seed must be a nonnegative integer')
    return seed


def main():
    parser = argparse.ArgumentParser(description='Simulate process readings.')
    parser.add_argument('--seed', type=seed_value, default=SEED)
    args = parser.parse_args()
    print(make_report(args.seed))


if __name__ == '__main__':
    main()
