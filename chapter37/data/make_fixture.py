"""Regenerate the fixed synthetic teaching fixture."""
import csv
from pathlib import Path


def main():
    offsets = [-3,-2,-1,0,1,2,3]
    noise = [1,-1,0,0,0,-1,1]
    with Path(__file__).with_name('batches.csv').open('w',newline='',encoding='ascii') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['batch','line','setting','score'])
        for g,center,mean in [('A',13,65),('B',17,85)]:
            for i,(d,e) in enumerate(zip(offsets,noise),1):
                w.writerow([f'{g}{i:02}',g,center+d,mean-2*d+e])


if __name__ == '__main__':
    main()
