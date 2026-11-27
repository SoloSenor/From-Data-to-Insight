a, seen = 'ABB', 'ABA'
print(f'{sum(x==y for x,y in zip(a,seen))/len(a):.3f}')
