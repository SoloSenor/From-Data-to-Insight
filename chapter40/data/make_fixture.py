import csv
from pathlib import Path

with Path(__file__).with_name('batches.csv').open('w',encoding='ascii',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['batch','day','intake_index','moisture','line','score'])
    for d in range(1,43):
        x=4+d*5%13
        m=3+d*7%11
        c='C' if d>=33 and d%3==0 else ('A' if d%3 else 'B')
        y=55+1.8*x-0.7*m+{'A':0,'B':4,'C':-6}[c]+(d%4-1.5)
        w.writerow([f'B{d:02d}',d,'' if d%9==0 else x,'' if d%7==0 else m,
                    '' if d%11==0 else c,f'{y:.2f}'])
