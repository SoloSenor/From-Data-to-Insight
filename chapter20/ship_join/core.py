"""Join synthetic shipments under explicit key and total contracts."""
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re

import pandas as pd

BATCH = ['shipment_id', 'site_id', 'kg']
SITE = ['site_id', 'site_name']
MONTHS = ('Jan', 'Feb')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_rows(raw, columns):
    reader = csv.reader(StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    require(next(reader, None) == columns, 'Unexpected CSV header.')
    rows = []
    for cells in reader:
        require(len(cells) == len(columns), 'Unexpected CSV row width.')
        rows.append(cells)
    return pd.DataFrame(rows, columns=columns, dtype='string')


def check_sites(column):
    require(column.str.fullmatch(r'[0-9]{3}').all(), 'Invalid site_id.')


def integer_total(column):
    return sum(map(int, column.dropna()))


def read_batch(raw, month):
    frame = read_rows(raw, BATCH)
    check_sites(frame['site_id'])
    require(frame['shipment_id'].str.fullmatch(r'T[0-9]+').all(), 'Invalid shipment_id.')
    require(frame['kg'].str.fullmatch(r'(?:0|[1-9][0-9]{0,8})').all(), 'Invalid kg.')
    frame['kg'] = frame['kg'].astype('Int64')
    return frame.assign(month=month)


def reshape(joined):
    long = (joined.groupby(['site_id', 'month'], sort=True, as_index=False)
            .agg(kg=('kg', 'sum'), shipment_count=('shipment_id', 'size')))
    wide = long.pivot(index='site_id', columns='month', values='kg').reindex(columns=MONTHS)
    wide = wide.astype('Int64').rename_axis(columns=None).reset_index()
    recovered = (wide.melt(id_vars='site_id', value_vars=list(MONTHS),
                           var_name='month', value_name='kg').dropna(subset=['kg']))
    key = ['site_id', 'month']
    original = long[key + ['kg']].sort_values(key).reset_index(drop=True)
    inverse = recovered.sort_values(key).reset_index(drop=True)
    require(inverse.equals(original), 'Wide/long round-trip mismatch.')
    require(integer_total(long['kg']) == integer_total(joined['kg']), 'Grouped kg mismatch.')
    require(integer_total(long['shipment_count']) == len(joined), 'Grouped count mismatch.')
    return long, wide


def render(jan_raw, feb_raw, sites_raw):
    batches = [read_batch(raw, month) for raw, month in zip((jan_raw, feb_raw), MONTHS)]
    shipments = pd.concat(batches, ignore_index=True)
    require(shipments['shipment_id'].is_unique, 'Repeated shipment_id across input rows.')
    sites = read_rows(sites_raw, SITE)
    check_sites(sites['site_id'])
    require(sites['site_name'].str.fullmatch(r'[A-Za-z]+(?: [A-Za-z]+)*').all(), 'Invalid site_name.')
    require(sites['site_id'].is_unique, 'Repeated site_id in lookup.')
    joined = shipments.merge(sites, how='left', on='site_id', sort=False,
                             validate='many_to_one', indicator='match_status')
    before = integer_total(shipments['kg'])
    require(len(joined) == len(shipments) and joined['shipment_id'].is_unique, 'Shipment count changed.')
    require(integer_total(joined['kg']) == before, 'Shipment total changed.')
    original = shipments.set_index('shipment_id')[['site_id', 'month', 'kg']].sort_index()
    retained = joined.set_index('shipment_id')[['site_id', 'month', 'kg']].sort_index()
    require(retained.equals(original), 'Shipment-level values changed.')
    left_only = joined.loc[joined['match_status'].eq('left_only')]
    unused = sites.loc[~sites['site_id'].isin(shipments['site_id'])]
    matched = joined.loc[joined['match_status'].eq('both')]
    require(len(left_only) + len(matched) == len(shipments) and
            integer_total(left_only['kg']) + integer_total(matched['kg']) == before,
            'Match buckets do not reconcile.')
    long, wide = reshape(joined)
    totals = dict(input_rows=len(shipments), joined_rows=len(joined), total_kg=before,
                  matched_rows=len(matched), matched_kg=integer_total(matched['kg']),
                  unmatched_rows=len(left_only), unmatched_kg=integer_total(left_only['kg']),
                  unused_lookup_rows=len(unused), group_rows=len(long),
                  months={m: {'rows': len(f), 'kg': integer_total(f['kg'])}
                          for m, f in zip(MONTHS, batches)})
    lineage = dict(input_sha256={n: sha256(raw).hexdigest() for n, raw in
                                 zip(('jan.csv', 'feb.csv', 'sites.csv'), (jan_raw, feb_raw, sites_raw))},
                   join='left', cardinality='many_to_one', key='site_id',
                   wide_blank='no shipment for site/month', totals=totals)
    csv_files = {'joined.csv': joined, 'unmatched-shipments.csv': left_only,
                 'unused-sites.csv': unused, 'totals-long.csv': long, 'totals-wide.csv': wide}
    result = {name: table.to_csv(index=False, lineterminator='\n') for name, table in csv_files.items()}
    result['lineage.json'] = json.dumps(lineage, indent=2) + '\n'
    result['report.txt'] = ('Synthetic shipment reconciliation\n' +
                            ''.join(f'{k}={v}\n' for k, v in totals.items() if k != 'months'))
    return result


def load(directory):
    root = Path(directory)
    return render(*(p.read_bytes() for p in [root / n for n in ('jan.csv', 'feb.csv', 'sites.csv')]))
