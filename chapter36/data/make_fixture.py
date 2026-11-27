"""Generate fixed-count teaching outcomes, not a live randomization log."""
import csv
from pathlib import Path
from random import Random


def main():
    rng = Random(3601)
    arms = list('A'*2000 + 'B'*2000)
    rng.shuffle(arms)
    targets = {'A': (400,80), 'B': (520,130)}
    events = {a: [set(rng.sample(range(2000), k)) for k in ks]
              for a,ks in targets.items()}
    seen = dict(A=0,B=0)
    with Path(__file__).with_name('outcomes.csv').open('w',newline='',encoding='ascii') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['unit','arm','start_day','converted','complaint'])
        for i,a in enumerate(arms):
            j = seen[a]
            seen[a] += 1
            w.writerow([f'U{i+1:04}',a,1+i*14//4000,
                        *(int(j in s) for s in events[a])])


if __name__ == '__main__':
    main()
