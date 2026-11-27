from clean_qc.core import shift_value
for raw in [' DAY ', 'b', 'swing', '']:
    value = shift_value(raw)
    print(repr(raw), value.text or 'UNMAPPED', value.state)
