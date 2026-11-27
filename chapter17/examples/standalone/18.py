from datetime import timedelta
from quality_audit.rules import MAX_LAG_HOURS

limit = timedelta(hours=MAX_LAG_HOURS)
for lag in (limit, limit + timedelta(seconds=1)):
    print(int(lag.total_seconds()), lag > limit)
