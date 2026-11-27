from datetime import timedelta
from quality_audit.rules import MAX_LAG_HOURS

threshold = timedelta(hours=MAX_LAG_HOURS)
for second in (-1, 0, 1):
    lag = threshold + timedelta(seconds=second)
    print(int(lag.total_seconds()), lag > threshold)
