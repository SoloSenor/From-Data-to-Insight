from source_audit.core import RETRYABLE
print([(n, n in RETRYABLE) for n in (401, 404, 429, 503)])
