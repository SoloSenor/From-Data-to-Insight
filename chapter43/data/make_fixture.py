"""Reproduce the chapter 43 teaching fixture."""
import csv
from pathlib import Path
import random


def generate(path):
    rng = random.Random(4307)
    with Path(path).open('w', newline='', encoding='ascii') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(['day', 'shift', 'moisture', 'binder', 'proxy', 'strength'])
        for day in range(1, 109):
            shift = 'B' if day % 2 == 0 else 'A'
            x = rng.uniform(7, 10) if day < 95 else rng.uniform(10.2, 12.2)
            binder = rng.uniform(0.5, 0.9)
            proxy = 2 * x + rng.uniform(-0.22, 0.22)
            y = 225 + 5 * (x - 8) + 14 * (binder - 0.7)
            y += 0.9 * (shift == 'B') - 12 * max(x - 10, 0)
            y += rng.gauss(0, 0.7 if shift == 'A' else 1.5)
            writer.writerow([day, shift, *[f'{v:.5f}' for v in (x, binder, proxy, y)]])


if __name__ == '__main__':
    generate(Path(__file__).with_name('batches.csv'))
