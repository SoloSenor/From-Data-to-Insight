from effect_lab.core import load_pairs
print({k: len(v) for k,v in load_pairs('data/paired-scenarios.csv').items()})
