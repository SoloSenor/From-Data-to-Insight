"""Create a synthetic, label-free table of process readings."""
import csv
from pathlib import Path

import numpy as np


def generate(path):
    rng = np.random.default_rng(470)
    centers = np.array([[-2.6, -0.4], [0.2, 2.2], [2.6, -0.6]])
    z = centers[rng.choice(3, 600, p=[0.33, 0.36, 0.31])]
    z += rng.normal(0, 0.55, z.shape)
    z[420:] += [0.40, -0.30]
    z[[31, 104, 211, 540]] += [[5, 5], [-5, 3], [5, -4], [5, 5]]
    a, b = z.T
    readings = np.column_stack((
        9 + 0.8*a, 43 + 1.1*a + rng.normal(0, 0.27, len(a)),
        21 + b, 10000 + rng.normal(0, 300, len(a)),
    ))
    with Path(path).open('w', encoding='ascii', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['day', 'moisture', 'sensor_proxy', 'strength_signal', 'aux_counter'])
        writer.writerows([i, *(f'{v:.6f}' for v in row)]
                         for i, row in enumerate(readings, 1))


if __name__ == '__main__':
    generate(Path(__file__).with_name('batches.csv'))
