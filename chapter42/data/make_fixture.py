"""Generate a deterministic synthetic dataset, with one record per day."""
import csv
from pathlib import Path
from random import Random


def generate(path):
    rng = Random(42)
    with Path(path).open('w', encoding='ascii', newline='') as stream:
        w = csv.writer(stream, lineterminator='\n')
        w.writerow(['batch', 'day', 'intake', 'moisture', 'score', 'label_day'])
        for day in range(1, 97):
            x, m, err = [rng.uniform(-1, 1) for _ in range(3)]
            gain = 6 if day < 57 else 9
            score = 60 + 4*x - 3*m + gain*x*m + (1.2 if day>=69 else 0) + 1.4*err
            w.writerow([f'B{day:03d}', day, f'{10+4*x:.6f}', f'{8+2*m:.6f}',
                        f'{score:.6f}', day+2])


if __name__ == '__main__':
    generate(Path(__file__).with_name('batches.csv'))
