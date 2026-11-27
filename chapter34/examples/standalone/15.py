ref, new = {'B': 12, 'A': 11}, {'A': 13, 'B': 11}
if ref.keys() != new.keys():
    raise ValueError('Pair IDs do not match.')
print([new[k]-ref[k] for k in sorted(ref)])
