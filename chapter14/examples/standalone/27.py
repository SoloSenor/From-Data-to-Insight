import numpy as np
from process_sim.model import SCENARIOS, draw_noise, simulate

batch_z, within_z = draw_noise()
a, b = [simulate(s, batch_z, within_z) for s in SCENARIOS[:2]]
print(np.array_equal(a, b[:, :4]))
print(f'{a.mean(axis=1).std():.3f}', f'{b.mean(axis=1).std():.3f}')
