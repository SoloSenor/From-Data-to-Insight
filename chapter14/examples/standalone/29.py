from process_sim.model import SCENARIOS, draw_noise, simulate, summarize

for seed in (1402, 1403):
    x = simulate(SCENARIOS[0], *draw_noise(seed))
    outside, total = summarize(x)[3:]
    print(seed, f'{outside / total:.2%}')
