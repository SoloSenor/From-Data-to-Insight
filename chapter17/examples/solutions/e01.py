expected = {'B001', 'B002', 'B003', 'B004'}
received = {'B001', 'B003', 'B005'}
print('missing:', sorted(expected - received))
print('unexpected:', sorted(received - expected))
print(f'coverage: {len(expected & received)}/{len(expected)}')
