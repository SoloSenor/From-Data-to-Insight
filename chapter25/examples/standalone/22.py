from mix_audit.core import read_data, summarize, weighted_mean
x = read_data('data/pellets.csv').query("period != 'current' or shift != 'day'")
s = summarize(x, ['period', 'shift'])
try:
    weighted_mean(s, 'current', {'day': .5, 'night': .5})
except ValueError as exc:
    print(exc)
