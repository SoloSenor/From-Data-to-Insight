from sampling_audit.core import load
pop = load('data/population.csv')
for subset in (pop, [r for r in pop if r.covered], [r for r in pop if r.responded]):
    print(sum(r.event for r in subset), len(subset))
