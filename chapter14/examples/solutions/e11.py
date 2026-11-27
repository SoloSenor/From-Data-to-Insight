from process_sim.model import Scenario, theoretical_spreads

for n in (4, 16, 1600):
    _, mean_sd = theoretical_spreads(Scenario('case', n, 1.2))
    print(n, f'{mean_sd:.3f}')
