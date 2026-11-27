"""Deterministic synthetic fixture, not production data."""
import csv
from pathlib import Path
from random import Random


def generate(path):
    rng = Random(41)
    with Path(path).open('w', encoding='ascii', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['batch', 'day', 'intake', 'moisture', 'dust_proxy',
                         'vibration', 'ambient', 'score', 'recheck_score'])
        for day in range(1, 73):
            x, m, dust, vibration, ambient, err = [rng.uniform(-1, 1) for _ in range(6)]
            values = [10 + 4*x, 8 + 2*m, 20 + x + 2*dust,
                      4 + vibration, 25 + 3*ambient]
            score = 60 + 4*x - 3*m + 15*x*m + 1.4*err
            writer.writerow([f'B{day:03d}', day] +
                            [f'{v:.6f}' for v in values + [score, score+0.1*ambient]])


if __name__ == '__main__':
    generate(Path(__file__).with_name('batches.csv'))
