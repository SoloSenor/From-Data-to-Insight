import csv
from hashlib import sha256
import json
import math
from pathlib import Path
import re

import pandas as pd


INPUTS = ('batches.csv', 'metadata.xlsx', 'samples.json')
BATCH = re.compile(r'[0-9]{3}', re.ASCII)
SAMPLE = re.compile(r'S[1-9][0-9]*', re.ASCII)
MASS = re.compile(r'[0-9]{1,9},[0-9]{2}', re.ASCII)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique_ids(values, pattern, label):
    for value in values:
        require(isinstance(value, str) and pattern.fullmatch(value),
                f'Invalid {label}')
    require(len(values) == len(set(values)), f'Duplicate {label}')


def read_batches(path, chunksize=2):
    # Check the header and record widths before pandas can infer an index.
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        require(stream.readline().rstrip('\r\n') == 'batch_id;mass_kg',
                'Unexpected CSV header')
        rows = csv.reader(stream, delimiter=';', strict=True)
        try:
            require(all(len(row) == 2 for row in rows), 'Ragged CSV row')
        except csv.Error as exc:
            raise ValueError('Malformed CSV record') from exc
        stream.seek(0)
        with pd.read_csv(stream, sep=';', dtype='string', keep_default_na=False,
                         chunksize=chunksize, index_col=False) as reader:
            chunks = list(reader)
    frame = pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame(
        {'batch_id': pd.Series(dtype='string'), 'mass_kg': pd.Series(dtype='string')})
    require(not frame.empty, 'Empty batch table')
    unique_ids(frame['batch_id'].tolist(), BATCH, 'CSV batch ID')
    raw = frame.pop('mass_kg')
    require(all(value == '' or MASS.fullmatch(value) for value in raw),
            'Invalid mass token')
    frame['mass_10g'] = pd.array(
        [int(s.replace(',', '')) if s else pd.NA for s in raw], dtype='Int64')
    return frame


def read_metadata(path):
    from openpyxl import load_workbook
    book = load_workbook(path, read_only=True, data_only=False)
    try:
        require(set(book.sheetnames) == {'batches', 'schema'}, 'Unexpected sheets')
        for sheet in book:
            require(not any(cell.data_type == 'f' for row in sheet.iter_rows()
                            for cell in row), 'Formulas are not accepted')
        rows = list(book['batches'].values)
        schema = list(book['schema'].values)
    finally:
        book.close()
    require(schema == [('field', 'unit'), ('mass_kg', 'kg'),
                       ('iron_pct', 'pct')], 'Unexpected Excel schema')
    require(bool(rows) and rows[0] == ('batch_id', 'line'), 'Unexpected Excel header')
    records = rows[1:]
    unique_ids([r[0] for r in records], BATCH, 'Excel batch ID')
    require(all(r[1] in {'L1', 'L2'} for r in records), 'Invalid production line')
    return pd.DataFrame(records, columns=['batch_id', 'line'], dtype='string')


def no_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, 'Duplicate JSON object key')
        obj[key] = value
    return obj


def invalid_constant(token):
    raise ValueError('Nonstandard JSON number: ' + token)


def read_samples(path, ids):
    payload = json.loads(Path(path).read_text(encoding='utf-8'),
                         object_pairs_hook=no_duplicate_keys,
                         parse_constant=invalid_constant)
    require(isinstance(payload, dict) and set(payload) == {'batches'}
            and isinstance(payload['batches'], list), 'Invalid JSON envelope')
    records = payload['batches']
    require(all(isinstance(r, dict) and set(r) == {'batch_id', 'samples'}
                and isinstance(r['samples'], list) for r in records),
            'Invalid JSON batch record')
    parents = [r['batch_id'] for r in records]
    unique_ids(parents, BATCH, 'JSON batch ID')
    require(set(parents) == set(ids), 'JSON batch set differs from CSV')
    for record in records:
        samples = record['samples']
        require(all(isinstance(s, dict) and set(s) == {'sample_id', 'iron_pct'}
                    for s in samples), 'Invalid sample record')
        unique_ids([s['sample_id'] for s in samples], SAMPLE, 'sample ID')
        for sample in samples:
            v = sample['iron_pct']
            require(v is None or (type(v) in (float, int) and 0 <= v <= 100
                                  and math.isfinite(v)), 'Invalid iron percentage')
    flat = pd.json_normalize(records, record_path='samples', meta='batch_id')
    return flat.reindex(columns=['batch_id', 'sample_id', 'iron_pct']).astype(
        {'batch_id': 'string', 'sample_id': 'string', 'iron_pct': 'Float64'})


def build(data, out):
    data, out = Path(data), Path(out)
    batches = read_batches(data / INPUTS[0])
    meta = read_metadata(data / INPUTS[1])
    require(set(meta['batch_id']) == set(batches['batch_id']),
            'Excel batch set differs from CSV')
    samples = read_samples(data / INPUTS[2], batches['batch_id'])
    stats = samples.groupby('batch_id', sort=False).agg(
        sample_rows=('sample_id', 'size'), measured_rows=('iron_pct', 'count'),
        mean_iron_pct=('iron_pct', 'mean')).reset_index()
    result = batches.merge(meta, on='batch_id', validate='one_to_one')
    result = result.merge(stats, on='batch_id', how='left', validate='one_to_one')
    for col in ('sample_rows', 'measured_rows'):
        result[col] = result[col].fillna(0).astype('Int64')
    hashes = {name: sha256((data / name).read_bytes()).hexdigest() for name in INPUTS}
    known = result['mass_10g'].sum(min_count=1)
    trace = {'batch_rows': len(result), 'sample_rows': len(samples),
             'measured_rows': int(samples['iron_pct'].count()),
             'known_mass_10g': None if pd.isna(known) else int(known),
             'mass_missing_rows': int(result['mass_10g'].isna().sum()),
             'input_sha256': hashes}
    out.mkdir(parents=True, exist_ok=False)
    for name, frame in [('batches', result), ('samples', samples)]:
        frame.to_parquet(out / f'{name}.parquet', engine='pyarrow', index=False)
        pd.testing.assert_frame_equal(
            pd.read_parquet(out / f'{name}.parquet', engine='pyarrow'), frame,
            check_exact=True)
        frame.to_csv(out / f'{name}.csv', index=False, lineterminator='\n',
                     float_format='%.3f')
    (out / 'lineage.json').write_text(json.dumps(trace, indent=2) + '\n',
                                    encoding='ascii')
    return trace
