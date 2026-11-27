observed = [296, 300, 304, 430]
for bound in [290, 320]:
    print(f'{(sum(observed) + 2 * bound) / 6 - 305:+.2f} N')
