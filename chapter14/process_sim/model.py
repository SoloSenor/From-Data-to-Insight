"""Simulate measurements under a two-level normal model."""
from dataclasses import dataclass
import math

import numpy as np

SEED = 1402
BATCHES = 4000
TARGET = 100.0
TOLERANCE = 2.0


@dataclass(frozen=True)
class Scenario:
    name: str
    size: int
    within_sd: float
    batch_sd: float = 0.8
    shift: float = 0.0


SCENARIOS = (
    Scenario('baseline', 4, 1.2),
    Scenario('more_readings', 16, 1.2),
    Scenario('less_within_noise', 4, 0.6),
    Scenario('shifted_center', 4, 1.2, shift=0.8),
)


def draw_noise(seed=SEED, batches=BATCHES, max_size=16):
    """Return independent shared batch draws and individual draws."""
    rng = np.random.Generator(np.random.PCG64(seed))
    return (rng.standard_normal((batches, 1)),
            rng.standard_normal((batches, max_size)))


def simulate(scenario, batch_z, within_z):
    """Reuse the same standard-normal draws in paired scenarios."""
    if (within_z.ndim != 2 or batch_z.shape != (within_z.shape[0], 1)
            or within_z.shape[0] == 0 or not 1 <= scenario.size <= within_z.shape[1]):
        raise ValueError('incompatible noise shapes or sample size')
    values = (scenario.within_sd, scenario.batch_sd, scenario.shift)
    if not all(math.isfinite(v) for v in values) or min(values[:2]) < 0:
        raise ValueError('invalid model parameters')
    return (TARGET + scenario.shift + scenario.batch_sd * batch_z
            + scenario.within_sd * within_z[:, :scenario.size])


def summarize(readings, target=TARGET, tolerance=TOLERANCE):
    """Summarize population spreads of the simulated values."""
    if readings.ndim != 2 or not readings.size or not np.all(np.isfinite(readings)):
        raise ValueError('expected a nonempty finite measurement matrix')
    if not math.isfinite(target) or not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError('invalid target or tolerance')
    means = readings.mean(axis=1)
    outside = np.abs(readings - target) > tolerance
    return (float(readings.mean()), float(readings.std(ddof=0)),
            float(means.std(ddof=0)), int(outside.sum()), int(readings.size))


def theoretical_spreads(scenario):
    """Return model SDs for one reading and for a batch mean."""
    return (math.hypot(scenario.batch_sd, scenario.within_sd),
            math.hypot(scenario.batch_sd, scenario.within_sd / math.sqrt(scenario.size)))


def make_report(seed=SEED):
    batch_z, within_z = draw_noise(seed)
    lines = [f'seed={seed},generator=PCG64,batches={BATCHES}',
             'scenario,n,mean_mm,read_sd_mm,avg_sd_mm,model_sd_mm,out,total,out_rate']
    for scenario in SCENARIOS:
        stats = summarize(simulate(scenario, batch_z, within_z))
        mean, sd, mean_sd, outside, total = stats
        _, model_mean_sd = theoretical_spreads(scenario)
        lines.append(f'{scenario.name},{scenario.size},{mean:.3f},{sd:.3f},'
                     f'{mean_sd:.3f},{model_mean_sd:.3f},{outside},{total},{outside / total:.2%}')
    return '\n'.join(lines)
