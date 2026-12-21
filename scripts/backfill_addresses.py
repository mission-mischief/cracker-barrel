"""
Backfill missing address data in cracker-barrel.json via Nominatim reverse geocoding.
Run once: python scripts/backfill_addresses.py
"""

import json, time, requests

OUTPUT  = 'data/cracker-barrel.json'
HEADERS = {'User-Agent': 'cracker-barrel-dataset/1.0 (https://github.com/mission-mischief/cracker-barrel)'}


def reverse_geocode(lat, lng, retries=3):
    for attempt in range(retries):
        try:
            r = requests.get(
                'https://nominatim.openstreetmap.org/reverse',
                params={'lat': lat, 'lon': lng, 'format': 'json', 'addressdetails': 1},
                headers=HEADERS,
                timeout=10,
            )
            if r.status_code == 429:
                wait = 15 * (attempt + 1)
                print(f'  Rate limited, waiting {wait}s...')
                time.sleep(wait)
                continue
            if not r.text.strip():
                time.sleep(5)
                continue
            addr = r.json().get('address', {})
            road     = addr.get('road') or addr.get('pedestrian') or addr.get('path')
            house    = addr.get('house_number', '')
            street   = f'{house} {road}'.strip() if road else None
            city     = (addr.get('city') or addr.get('town') or
                        addr.get('village') or addr.get('hamlet'))
            state    = addr.get('ISO3166-2-lvl4', '').replace('US-', '') or addr.get('state')
            postcode = addr.get('postcode')
            return street, city, state, postcode
        except Exception as e:
            print(f'  Error (attempt {attempt+1}): {e}')
            time.sleep(5)
    return None, None, None, None


with open(OUTPUT, encoding='utf-8') as f:
    records = json.load(f)

missing = [r for r in records if not r.get('address') or not r.get('city')]
print(f'{len(missing)} records need reverse geocoding...')

for i, rec in enumerate(missing):
    street, city, state, postcode = reverse_geocode(rec['lat'], rec['lng'])
    if not rec.get('address'):  rec['address'] = street
    if not rec.get('city'):     rec['city']    = city
    if not rec.get('state'):    rec['state']   = state
    if not rec.get('zip'):      rec['zip']     = postcode
    print(f'[{i+1}/{len(missing)}] {rec["id"]} -> {rec["address"]}, {rec["city"]}, {rec["state"]} {rec["zip"]}')
    time.sleep(1.5)

records.sort(key=lambda x: (x.get('state') or '', x.get('city') or ''))

with open(OUTPUT, 'w', encoding='utf-8') as f:
    json.dump(records, f, indent=2)

print(f'\nDone. {OUTPUT} updated.')
