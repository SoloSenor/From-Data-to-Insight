"""Normalize only explicit source rules; never impute laboratory results."""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, localcontext
from hashlib import sha256
from pathlib import Path
import csv
import io
import json
import re

SCHEMA = ('batch_id', 'shift_raw', 'mass_value', 'mass_unit', 'moisture_value', 'moisture_unit')
FIELDS = ('batch_id', 'shift', 'shift_state', 'mass_g', 'mass_state', 'moisture_pct', 'moisture_state')
EVENTS = ('batch_id', 'field', 'source_value', 'source_unit', 'target_value', 'state', 'reason')
PROFILE = ('shift_group', 'rows', 'applicable', 'observed', 'missing', 'unknown', 'invalid',
           'not_applicable', 'coverage_pct', 'mean_observed_pct')
SHIFTS = {'a': 'A', 'day': 'A', 'b': 'B', 'night': 'B'}
TOKENS = {'': 'missing', '-': 'missing', 'unknown': 'unknown', 'n/a': 'not_applicable'}
MASS_FACTORS = {'mg': Decimal('0.001'), 'g': Decimal('1'), 'kg': Decimal('1000')}
MOISTURE_FACTORS = {'pct': Decimal('1'), 'fraction': Decimal('100')}
NUMBER = re.compile(r'-?[0-9]{1,12}(?:\.[0-9]{1,9})?')
KEY = re.compile(r'B[0-9]{2,8}')
VERSION = 'lab-clean-v1'


@dataclass(frozen=True)
class Value:
    text: str
    state: str
    reason: str


def decimal_text(value):
    if value.is_zero():
        return '0'
    text = format(value, 'f')
    return text.rstrip('0').rstrip('.') if '.' in text else text


def measurement(raw, unit, factors, target_unit, maximum=None):
    token = raw.strip()
    missing = TOKENS.get(token.casefold())
    if missing:
        return Value('', missing, 'source_token')
    factor = factors.get(unit.strip().casefold())
    if factor is None:
        return Value('', 'invalid', 'unrecognized_unit')
    if not NUMBER.fullmatch(token):
        return Value('', 'invalid', 'unrecognized_number_format')
    with localcontext() as ctx:
        ctx.prec = 40
        value = Decimal(token) * factor
        if value < 0 or (maximum is not None and value > maximum):
            return Value('', 'invalid', 'outside_range')
        text = decimal_text(value)
    reason = ('unit_conversion' if unit.strip().casefold() != target_unit else
              'canonical_format' if raw != text or unit != target_unit else 'unchanged')
    return Value(text, 'observed', reason)


def shift_value(raw):
    key = raw.strip().casefold()
    if key in SHIFTS:
        label = SHIFTS[key]
        return Value(label, 'observed', 'unchanged' if raw == label else 'approved_alias')
    state = TOKENS.get(key)
    if state in ('missing', 'unknown'):
        return Value('', state, 'source_token')
    return Value('', 'invalid', 'unrecognized_shift')


def read_raw(raw):
    reader = csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    if tuple(next(reader, [])) != SCHEMA:
        raise ValueError('Unexpected CSV header.')
    seen = set()
    for ordinal, row in enumerate(reader, 1):
        if len(row) != len(SCHEMA):
            raise ValueError(f'Wrong field count at record {ordinal}.')
        batch = row[0]
        if not KEY.fullmatch(batch) or batch in seen:
            raise ValueError(f'Invalid or repeated batch ID at record {ordinal}.')
        seen.add(batch)
        yield row


def clean(raw):
    rows, events = [], []
    for batch, shift, mass, mass_unit, moisture, moisture_unit in read_raw(raw):
        shift_result = shift_value(shift)
        mass_result = measurement(mass, mass_unit, MASS_FACTORS, 'g')
        moisture_result = measurement(moisture, moisture_unit, MOISTURE_FACTORS, 'pct', Decimal('100'))
        row = [batch]
        for field, token, unit, result in (
            ('shift', shift, '', shift_result), ('mass_g', mass, mass_unit, mass_result),
            ('moisture_pct', moisture, moisture_unit, moisture_result),
        ):
            row.extend((result.text, result.state))
            if result.reason != 'unchanged':
                events.append((batch, field, token, unit, result.text, result.state, result.reason))
        rows.append(dict(zip(FIELDS, row)))
    return rows, events


def format_ratio(numer, denom):
    if not denom:
        return ''
    with localcontext() as ctx:
        ctx.prec = 40
        ratio = Decimal(numer) / Decimal(denom)
        return format(ratio.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP), 'f')


def profile(rows):
    result = []
    for group in ('ALL', 'A', 'B', 'UNMAPPED'):
        subset = [r for r in rows if group == 'ALL' or (r['shift'] or 'UNMAPPED') == group]
        states = [r['moisture_state'] for r in subset]
        observed = states.count('observed')
        na = states.count('not_applicable')
        applicable = len(subset) - na
        with localcontext() as ctx:
            ctx.prec = 40
            total = sum(Decimal(r['moisture_pct']) for r in subset if r['moisture_state'] == 'observed')
        result.append((group, len(subset), applicable, observed, states.count('missing'),
                       states.count('unknown'), states.count('invalid'), na,
                       format_ratio(observed * 100, applicable), format_ratio(total, observed)))
    return result


def csv_text(header, rows):
    handle = io.StringIO(newline='')
    writer = csv.writer(handle, lineterminator='\r\n')
    writer.writerow(header)
    writer.writerows(rows)
    return handle.getvalue()


def render(raw):
    rows, events = clean(raw)
    counts = profile(rows)
    overall = counts[0]
    report = '\n'.join((f'Laboratory cleaning | {VERSION}', f'Rows retained: {overall[1]}',
                        f'Moisture: {overall[3]}/{overall[2]} observed among applicable rows',
                        f'Moisture coverage (%): {overall[8] or "NA"}',
                        f'Mean of observed moisture (%): {overall[9] or "NA"}',
                        f'Change or decision events: {len(events)}',
                        'No imputation; not a product release decision.'))
    trace = {'policy': VERSION, 'input_sha256': sha256(raw).hexdigest(), 'input_bytes': len(raw),
             'imputed': False, 'retained_rows': len(rows)}
    return report, {
        'cleaned.csv': csv_text(FIELDS, ((row[k] for k in FIELDS) for row in rows)),
        'changes.csv': csv_text(EVENTS, events),
        'moisture-profile.csv': csv_text(PROFILE, counts),
        'lineage.json': json.dumps(trace, sort_keys=True, indent=2) + '\n',
        'report.txt': report + '\n',
    }


def publish(source, destination):
    raw = Path(source).read_bytes()
    report, outputs = render(raw)
    target = Path(destination)
    target.mkdir()
    written = []
    try:
        for name, text in outputs.items():
            path = target / name
            with path.open('xb') as handle:
                written.append(path)
                handle.write(text.encode('utf-8'))
    except OSError:
        for path in reversed(written):
            path.unlink(missing_ok=True)
        target.rmdir()
        raise
    return report
