"""CSV validation and canonicalization. Every benchmark consumes this one output."""
import csv, io, math
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

ALIASES = {
    'date': {'date','datetime','timestamp','time'},
    'city': {'city','location','station','place'},
    'temp_c': {'temp_c','temperature','temperature_c','temp','temperature (c)'},
    'humidity_pct': {'humidity_pct','humidity','relative_humidity'},
    'wind_kmh': {'wind_kmh','wind_speed','wind_speed_kmh','windspeed'},
    'precip_mm': {'precip_mm','precipitation','rainfall','precipitation_mm'},
}
NUMERIC = ['temp_c','humidity_pct','wind_kmh','precip_mm']
RANGES = {'temp_c':(-90,65),'humidity_pct':(0,100),'wind_kmh':(0,500),'precip_mm':(0,2000)}

def normalize_csv(raw: bytes, output_path: str):
    try: text = raw.decode('utf-8-sig')
    except UnicodeDecodeError as e: raise ValueError('CSV must be UTF-8 encoded.') from e
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames: raise ValueError('The uploaded CSV has no header row.')
    normalized = {str(k).strip().lower(): k for k in reader.fieldnames if k}
    mapping = {}
    for field, aliases in ALIASES.items():
        found = next((normalized[a] for a in aliases if a in normalized), None)
        if found is not None: mapping[field] = found
    missing_cols = [x for x in ('date', *NUMERIC) if x not in mapping]
    if missing_cols: raise ValueError('Missing required columns: ' + ', '.join(missing_cols))
    accepted, rejected, missing_counts, errors = [], 0, {k:0 for k in NUMERIC}, []
    for line_no, row in enumerate(reader, start=2):
        rec = {'date': (row.get(mapping['date']) or '').strip(), 'city': (row.get(mapping.get('city'), '') or '').strip() or 'Unknown'}
        if not rec['date']:
            rejected += 1; errors.append(f'Row {line_no}: missing date; row excluded.'); continue
        # Keep source date text but reject obviously invalid date strings.
        try: datetime.fromisoformat(rec['date'].replace('Z','+00:00'))
        except ValueError:
            rejected += 1; errors.append(f'Row {line_no}: invalid date "{rec["date"]}"; row excluded.'); continue
        invalid = False
        row_missing = []
        for field in NUMERIC:
            raw_value = (row.get(mapping[field]) or '').strip()
            if not raw_value:
                rec[field] = None; row_missing.append(field); continue
            try: value = float(Decimal(raw_value))
            except (InvalidOperation, ValueError):
                rejected += 1; errors.append(f'Row {line_no}: invalid {field} value "{raw_value}"; row excluded.'); invalid=True; break
            low, high = RANGES[field]
            if not math.isfinite(value) or not low <= value <= high:
                rejected += 1; errors.append(f'Row {line_no}: {field} outside allowed range [{low}, {high}]; row excluded.'); invalid=True; break
            rec[field] = value
        if not invalid:
            accepted.append(rec)
            for field in row_missing: missing_counts[field] += 1
    if not accepted: raise ValueError('No valid records remain after validation. Check the date and numeric columns.')
    means = {f: sum(r[f] for r in accepted if r[f] is not None) / max(1, sum(r[f] is not None for r in accepted)) for f in NUMERIC}
    imputed = 0
    for r in accepted:
        for f in NUMERIC:
            if r[f] is None: r[f] = means[f]; imputed += 1
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['date','city',*NUMERIC])
        for r in accepted:
            city = r['city'].replace(',', ' ').replace('\n',' ').replace('\r',' ').strip() or 'Unknown'
            w.writerow([r['date'], city, *[format(Decimal(str(r[k])).quantize(Decimal('0.001'), rounding=ROUND_HALF_UP), 'f') for k in NUMERIC]])
    return {'rows_received': len(accepted)+rejected, 'valid_rows':len(accepted), 'rejected_rows':rejected,
            'imputed_values':imputed, 'missing_by_column':missing_counts, 'errors':errors[:100],
            'columns': ['date','city',*NUMERIC]}
