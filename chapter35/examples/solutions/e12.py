from compare_lab.core import analyze
r = analyze(dict(design='binary_independent', table=[[2,18],[7,13]]))
print(f"{r['effect']:.2f}",r['n'])
