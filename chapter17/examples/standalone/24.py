from quality_audit.report import summarize
from quality_audit.source import Snapshot

empty = Snapshot('demo', 0, ())
print(summarize(empty, []))
