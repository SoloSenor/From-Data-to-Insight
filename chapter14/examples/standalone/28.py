from process_sim.model import SCENARIOS, theoretical_spreads

for s in SCENARIOS[:3]:
    reading, average = theoretical_spreads(s)
    print(s.name, f'{reading:.3f}', f'{average:.3f}')
