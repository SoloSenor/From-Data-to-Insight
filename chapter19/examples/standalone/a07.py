events = ['E1', 'E2', 'E2', 'E2']
conflicts = {'E2'}
print(sum(e in conflicts for e in events), len(conflicts))
