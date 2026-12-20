"""
Scrape Cracker Barrel store locations from shop.crackerbarrel.com/select-stores

Strategy:
  1. Fetch the directory page — lists all stores by number, city, state
  2. Extract individual store URLs from the listing
  3. Fetch each store page, pull lat/lng from JSON-LD or Google Maps href
  4. Output data/cracker-barrel.json

Run: python scripts/fetch_cracker_barrel.py
Resume-capable: checkpoints every 200 stores.
"""

import json
import os
import re
import time
import requests
from urllib.parse import urljoin, urlparse

BASE_URL   = 'https://shop.crackerbarrel.com'
DIR_URL    = 'https://shop.crackerbarrel.com/select-stores'
OUTPUT     = 'data/cracker-barrel.json'
CHECKPOINT = 'data/checkpoint.json'
TIMEOUT    = 15
DELAY      = 0.5

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
}

LD_JSON_RE = re.compile(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>', re.DOTALL)
COORDS_RE  = re.compile(r'destination=(-?\d+\.?\d*),(-?\d+\.?\d*)')
STORE_RE   = re.compile(r'href="(/select-stores/[^"]+)"')

def get(url):
    return requests.get(url, headers=HEADERS, timeout=TIMEOUT)

# ── Step 1: get all store URLs from directory ─────────────────────────────────

def fetch_store_urls():
    print('Fetching Cracker Barrel directory...')
    r = get(DIR_URL)
    urls = list(dict.fromkeys(
        urljoin(BASE_URL, m) for m in STORE_RE.findall(r.text)
        if m != '/select-stores' and m != '/select-stores/'
    ))
    print(f'Found {len(urls)} store URLs')
    return urls

# ── Step 2: parse a store page ────────────────────────────────────────────────

def parse_store_page(url, html):
    lat = lng = None
    street = city = state = zip_code = phone = name = None

    for raw in LD_JSON_RE.findall(html):
        try:
            data = json.loads(raw)
            nodes = data if isinstance(data, list) else data.get('@graph', [data])
            for node in nodes:
                geo = node.get('geo', {})
                if geo.get('latitude') and geo.get('longitude'):
                    lat = float(geo['latitude'])
                    lng = float(geo['longitude'])
                    addr = node.get('address', {})
                    name     = node.get('name') or 'Cracker Barrel'
                    street   = addr.get('streetAddress')
                    city     = addr.get('addressLocality')
                    state    = (addr.get('addressRegion') or '').replace('US-', '')
                    zip_code = (addr.get('postalCode') or '')[:5] or None
                    phone    = (node.get('telephone') or '').strip() or None
                    break
        except Exception:
            pass
        if lat is not None:
            break

    # Fallback: Google Maps destination= link
    if lat is None:
        m = COORDS_RE.search(html)
        if m:
            lat, lng = float(m.group(1)), float(m.group(2))

    if lat is None:
        return None

    slug = urlparse(url).path.strip('/').replace('/', '_')
    today = __import__('datetime').date.today().isoformat()

    return {
        'id':          f'cracker_barrel_{slug}',
        'name':        name or 'Cracker Barrel',
        'brand':       'Cracker Barrel',
        'type':        'cracker_barrel',
        'address':     street,
        'city':        city,
        'state':       state.upper() if state else None,
        'zip':         zip_code,
        'lat':         lat,
        'lng':         lng,
        'phone':       phone,
        'store_url':   url,
        'verified':    False,
        'active':      True,
        'flagged':     False,
        'flagCount':   0,
        'ratingAvg':   None,
        'ratingCount': 0,
        'lastUpdated': today,
    }

# ── Resume helpers ────────────────────────────────────────────────────────────

def load_checkpoint():
    try:
        with open(CHECKPOINT, encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return {'done_urls': [], 'stores': []}

def save_checkpoint(cp):
    with open(CHECKPOINT, 'w', encoding='utf-8') as f:
        json.dump(cp, f)

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    os.makedirs('data', exist_ok=True)

    cp = load_checkpoint()
    done = set(cp['done_urls'])
    stores = cp['stores']

    if stores:
        print(f'Resuming — {len(stores)} stores already scraped')

    all_urls = fetch_store_urls()
    if not all_urls:
        print('No store URLs found — check if site structure changed')
        return

    todo = [u for u in all_urls if u not in done]
    print(f'{len(todo)} stores to scrape')

    errors = 0
    for i, url in enumerate(todo):
        try:
            r = get(url)
            if r.status_code != 200:
                errors += 1
                print(f'[{i+1}/{len(todo)}] HTTP {r.status_code} — {url}')
                time.sleep(DELAY)
                continue

            store = parse_store_page(url, r.text)
            if store:
                stores.append(store)
                if (i + 1) % 100 == 0:
                    print(f'[{i+1}/{len(todo)}] {store["city"]}, {store["state"]} — {len(stores)} total')
            else:
                errors += 1
                print(f'[{i+1}/{len(todo)}] No coords — {url}')

        except Exception as e:
            errors += 1
            print(f'[{i+1}/{len(todo)}] Error: {e}')

        done.add(url)

        if (i + 1) % 200 == 0:
            save_checkpoint({'done_urls': list(done), 'stores': stores})
            print(f'  Checkpoint saved — {len(stores)} stores')

        time.sleep(DELAY)

    with open(OUTPUT, 'w', encoding='utf-8') as f:
        json.dump(stores, f, indent=2)
    print(f'\nDone. {len(stores)} stores written to {OUTPUT}')
    print(f'Errors / no-coords: {errors}')

if __name__ == '__main__':
    main()
