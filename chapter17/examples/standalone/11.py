expected = {'B001', 'B002', 'B003'}
received = {'B001', 'B003', 'B004'}
print('not received:', sorted(expected - received))
print('unexpected:', sorted(received - expected))
print(f'population coverage: {len(expected & received)}/{len(expected)}')
