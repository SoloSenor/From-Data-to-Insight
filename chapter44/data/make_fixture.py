"""Reproduce the synthetic chapter 44 classification data."""
import csv
import math
from pathlib import Path
import random


def generate(path):
    rng = random.Random(4417)
    with Path(path).open('w', encoding='ascii', newline='') as handle:
        w = csv.writer(handle, lineterminator='\n')
        w.writerow(['day', 'moisture_pct', 'airflow_index', 'repeat_check'])
        for day in range(1, 401):
            moisture = rng.gauss(0.15 if day > 300 else 0, 1)
            airflow = rng.gauss(0, 1)
            log_odds = -2.45 + 1.30 * moisture - 1.05 * airflow
            event = int(rng.random() < 1 / (1 + math.exp(-log_odds)))
            w.writerow([day, f'{8 + 0.8 * moisture:.5f}',
                        f'{2000 + 160 * airflow:.5f}', event])


if __name__ == '__main__':
    generate(Path(__file__).with_name('batches.csv'))
