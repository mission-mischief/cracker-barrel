"""
cleanup.py — Fill missing city/state/zip in cracker-barrel.json
Uses nearest zip centroid from uszips.csv

Run: python scripts/cleanup.py
"""

import json, math
from pathlib import Path

INPUT  = 'data/cracker-barrel.json'
OUTPUT = 'data/cracker-barrel.json'
ZIPS   = r'C:\Users\uthin\Desktop\home-depot\data\uszips.csv'

US_BBOX = {'minLat': 17.0, 'maxLat': 72.0, 'minLng': -180.0, 'maxLng': -60.0}

print('Loading zip centroids...')
zips = []
with open(ZIPS, encoding='utf-8') as f:
    headers = f.readline().replace('"','').strip().split(',')
    zi, lati, lngi, ci, si = (headers.index(x) for x in ['zip','lat','lng','city','state_id'])
    for line in f:
        cols = line.strip().split(',')
        try:
            zips.append({
                'zip':   cols[zi].replace('"',''),
                'lat':   float(cols[lati].replace('"','')),
                'lng':   float(cols[lngi].replace('"','')),
                'city':  cols[ci].replace('"',''),
                'state': cols[si].replace('"',''),
            })
        except (ValueError, IndexError):
            continue
print(f'Loaded {len(zips)} zip centroids')

def dist_km(lat1, lng1, lat2, lng2):
    R = 6371
    dlat, dlng = math.radians(lat2-lat1), math.radians(lng2-lng1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlng/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

def nearest_zip(lat, lng):
    best, best_dist = None, float('inf')
    for z in zips:
        d = dist_km(lat, lng, z['lat'], z['lng'])
        if d < best_dist:
            best_dist, best = d, z
    return best

records = json.loads(Path(INPUT).read_text(encoding='utf-8'))
print(f'Input: {len(records)} records')

dropped = changed = 0
results = []

for rec in records:
    lat, lng = rec.get('lat'), rec.get('lng')

    if not lat or not lng or \
       lat < US_BBOX['minLat'] or lat > US_BBOX['maxLat'] or \
       lng < US_BBOX['minLng'] or lng > US_BBOX['maxLng']:
        print(f"  DROP [{rec['id']}] — OOB: {lat},{lng}")
        dropped += 1
        continue

    z = nearest_zip(lat, lng)
    if z:
        updates = []
        if not rec.get('city'):  rec['city']  = z['city'];  updates.append(f"city={z['city']}")
        if not rec.get('state'): rec['state'] = z['state']; updates.append(f"state={z['state']}")
        if not rec.get('zip'):   rec['zip']   = z['zip'];   updates.append(f"zip={z['zip']}")
        if updates: changed += 1

    results.append(rec)

Path(OUTPUT).write_text(json.dumps(results, indent=2), encoding='utf-8')
print(f'Dropped: {dropped} | Changed: {changed} | Output: {len(results)}')
