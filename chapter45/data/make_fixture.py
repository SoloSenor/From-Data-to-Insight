"""Generate a synthetic binary classification fixture."""
import csv
from pathlib import Path

import numpy as np


def generate(path):
    rng = np.random.default_rng(451)
    x = rng.normal(size=(900, 3)).round(6)
    a, b, noise = x.T
    interaction = np.where(a * b > 0, 1, -1)
    strength = np.where(np.arange(len(x)) < 720, 2.4, 0.0)
    logit = -1.0 + 0.9 * a + strength * interaction
    y = rng.binomial(1, 1 / (1 + np.exp(-logit)))
    with path.open('w', encoding='ascii', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(['day', 'sensor_a', 'sensor_b', 'noise', 'event'])
        for day, (features, event) in enumerate(zip(x, y), 1):
            writer.writerow([day, *(f'{v:.6f}' for v in features), event])


if __name__ == '__main__':
    generate(Path(__file__).with_name('batches.csv'))
