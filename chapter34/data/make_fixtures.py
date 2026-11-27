"""Build deterministic fixtures; these are not random samples or plant data."""
import csv
from pathlib import Path


def main():
    recipes = [('small_precise', 0.25, 0.5, 50), ('wide_uncertain', 1.25, 2.5, 3),
               ('useful_gain', 1.75, 0.5, 12), ('clear_harm', -1.75, 0.5, 12)]
    path = Path(__file__).with_name('paired-scenarios.csv')
    with path.open('w', encoding='ascii', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(('scenario', 'pair', 'reference', 'candidate'))
        for name, effect, spread, reps in recipes:
            for i in range(2 * reps):
                ref = 20 + i % 5
                delta = effect + (spread if i % 2 else -spread)
                writer.writerow((name, f'P{i+1:03}', ref, ref + delta))


if __name__ == '__main__':
    main()
