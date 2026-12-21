# Cracker Barrel Store Locations

A static JSON dataset of all Cracker Barrel restaurant and retail store locations in the United States, including coordinates, addresses, and contact information.

## Data

`data/cracker-barrel.json` contains ~647 store records with the following fields:

| Field | Description |
|---|---|
| `id` | Unique identifier (`cracker_barrel_{osm_id}`) |
| `name` | Store name |
| `brand` | Always `"Cracker Barrel"` |
| `type` | Always `"cracker_barrel"` |
| `address` | Street address |
| `city` | City |
| `state` | State abbreviation |
| `zip` | ZIP code |
| `lat` | Latitude |
| `lng` | Longitude |
| `phone` | Phone number |
| `store_url` | Store or brand URL |
| `osm_id` | OpenStreetMap element ID |
| `lastUpdated` | Date the record was last refreshed |

## Data Sources

Primary location data is sourced from **[OpenStreetMap](https://www.openstreetmap.org)** via the **[Overpass API](https://overpass-api.de)**. Missing address fields are backfilled via **[Nominatim](https://nominatim.org)** reverse geocoding.

OpenStreetMap data is available under the [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/).

> © OpenStreetMap contributors

## License

MIT © 2026 [Loyal9 LLC](https://loyal9.com)
