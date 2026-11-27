expected = {'B001', 'B002'}
received = {'B001': '0'}
print(f'{sum(v != "" for v in received.values()) / len(received):.0%}')
