"""
Fetch all Cracker Barrel locations via the Overpass API (OpenStreetMap).
Single query, no API key, no rate limits, full address + coordinates.

Run: python scripts/fetch_cracker_barrel.py
"""

import json
import os
import datetime
import requests

OUTPUT = 'data/cracker-barrel.json'

OVERPASS_MIRRORS = [
    'https://overpass.kumi.systems/api/interpreter',
    'https://overpass-api.de/api/interpreter',
    'https://maps.mail.ru/osm/tools/overpass/api/interpreter',
]

# Query all OSM nodes/ways/relations tagged as Cracker Barrel in the US
QUERY = '''
[out:json][timeout:60];
(
  node["name"="Cracker Barrel"]["amenity"="restaurant"]["addr:country"!="CA"](24.5,-124.5,49.5,-66.9);
  node["name"="Cracker Barrel"]["shop"="gift"](24.5,-124.5,49.5,-66.9);
  node["brand"="Cracker Barrel"](24.5,-124.5,49.5,-66.9);
  way["brand"="Cracker Barrel"](24.5,-124.5,49.5,-66.9);
);
out center tags;
'''

HEADERS = {'User-Agent': 'cracker-barrel-dataset/1.0 (https://github.com/mission-mischief/cracker-barrel)'}


def fetch():
    print('Querying Overpass API...')
    for url in OVERPASS_MIRRORS:
        try:
            r = requests.post(url, data={'data': QUERY}, headers=HEADERS, timeout=90)
            r.raise_for_status()
            print(f'Success via {url}')
            return r.json()
        except requests.exceptions.RequestException as e:
            print(f'Mirror failed ({url}): {e}')
    raise RuntimeError('All Overpass mirrors failed')


def build_record(el, today):
    tags = el.get('tags', {})

    # coordinates — nodes have lat/lon directly; ways have center
    if el['type'] == 'node':
        lat = el.get('lat')
        lng = el.get('lon')
    else:
        center = el.get('center', {})
        lat = center.get('lat')
        lng = center.get('lon')

    ref = tags.get('ref') or tags.get('brand:wikidata', '')
    osm_id = f"{el['type']}/{el['id']}"

    return {
        'id':          f'cracker_barrel_{el["id"]}',
        'name':        tags.get('name', 'Cracker Barrel'),
        'brand':       'Cracker Barrel',
        'type':        'cracker_barrel',
        'address':     tags.get('addr:street'),
        'city':        tags.get('addr:city'),
        'state':       tags.get('addr:state'),
        'zip':         tags.get('addr:postcode'),
        'lat':         lat,
        'lng':         lng,
        'phone':       tags.get('phone') or tags.get('contact:phone'),
        'store_url':   tags.get('website') or 'https://www.crackerbarrel.com/locations',
        'osm_id':      osm_id,
        'lastUpdated': today,
    }


def main():
    os.makedirs('data', exist_ok=True)
    today = datetime.date.today().isoformat()

    data = fetch()
    elements = data.get('elements', [])
    print(f'Raw elements returned: {len(elements)}')

    # Deduplicate by (lat, lng) rounded to 4 decimal places
    seen = set()
    results = []
    for el in elements:
        tags = el.get('tags', {})
        if el['type'] == 'node':
            lat, lng = el.get('lat'), el.get('lon')
        else:
            c = el.get('center', {})
            lat, lng = c.get('lat'), c.get('lon')

        if lat is None or lng is None:
            continue

        key = (round(lat, 4), round(lng, 4))
        if key in seen:
            continue
        seen.add(key)
        results.append(build_record(el, today))

    results.sort(key=lambda x: (x.get('state') or '', x.get('city') or ''))

    with open(OUTPUT, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)

    print(f'Done. {len(results)} locations written to {OUTPUT}')


if __name__ == '__main__':
    main()
