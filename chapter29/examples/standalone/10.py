from probability_lab.core import bayes
for p in (0.02, 0.10, 0.30):
    print(f'{p:.2f}', f'{bayes(p, 0.9, 0.1):.4f}')
