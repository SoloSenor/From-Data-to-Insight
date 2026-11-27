from process_sim.model import SCENARIOS, draw_noise, simulate

batch_z, within_z = draw_noise()
x = simulate(SCENARIOS[0], batch_z, within_z)
print(batch_z.shape, within_z.shape, x.shape)
