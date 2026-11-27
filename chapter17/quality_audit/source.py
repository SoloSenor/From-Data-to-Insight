"""Read the raw bytes once and parse the same snapshot without type inference."""
import csv
from dataclasses import dataclass
from hashlib import sha256
from io import StringIO
from pathlib import Path

HEADER = ('batch_id', 'line', 'checked', 'passed', 'tested_at', 'ingested_at')


@dataclass(frozen=True)
class Snapshot:
    digest: str
    size_bytes: int
    rows: tuple[tuple[str, ...], ...]


def read_snapshot(path):
    raw = Path(path).read_bytes()
    digest = sha256(raw).hexdigest()
    text = raw.decode('utf-8')
    reader = csv.reader(StringIO(text, newline=''), strict=True)
    rows = []
    try:
        if tuple(next(reader, [])) != HEADER:
            raise ValueError('Unexpected CSV header')
        for record_no, row in enumerate(reader, start=1):
            if len(row) != len(HEADER):
                raise ValueError(f'Record {record_no}: wrong field count')
            rows.append(tuple(row))
    except csv.Error as exc:
        raise ValueError('Malformed CSV') from exc
    return Snapshot(digest, len(raw), tuple(rows))
