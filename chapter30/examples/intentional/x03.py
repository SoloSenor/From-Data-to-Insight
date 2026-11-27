from sampling_audit.core import load, weighted
x = load('data/population.csv')[:3]
weighted(x, {'day': 80, 'night': 20})
