"""Generate the fully synthetic audit fixture."""
import csv
from pathlib import Path
import numpy as np


def generate(path):
    rng = np.random.default_rng(460)
    day = np.arange(1, 901)
    a = rng.normal(size=900)
    proxy = 0.98*a + 0.16*rng.normal(size=900)
    b = rng.normal(size=900)
    noise = rng.normal(size=900)
    group = np.where(day % 23 == 0, 'C', np.where(day % 3 == 0, 'B', 'A'))
    offset = np.where(day > 720, np.where(group == 'B', 1.7,
                                         np.where(group == 'C', 1, 0)), 0)
    z = -0.7 + 1.5*a + 0.6*b + offset
    event = rng.binomial(1, 1/(1+np.exp(-z)))
    with path.open('w', encoding='ascii', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['day', 'group', 'sensor_a', 'proxy_a', 'sensor_b', 'noise', 'event'])
        for i, g, *values, y in zip(day, group, a, proxy, b, noise, event):
            writer.writerow([i, g, *(f'{v:.8f}' for v in values), y])


if __name__ == '__main__':
    generate(Path(__file__).with_name('batches.csv'))
