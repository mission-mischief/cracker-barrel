# Cracker Barrel Store Locations

A dataset of Cracker Barrel restaurant and retail store locations across the United States, including coordinates, addresses, and contact information.

## About

This project scrapes and publishes a regularly updated JSON dataset of all Cracker Barrel locations in the US. It is intended for use in mapping applications, data analysis, and location-based services.

The dataset is automatically refreshed on the 1st of every month via GitHub Actions.

## Data

`data/cracker-barrel.json` contains all store records with the following fields:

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

Location data is sourced from **[OpenStreetMap](https://www.openstreetmap.org)** via the **[Overpass API](https://overpass-api.de)**.

OpenStreetMap is a free, open geographic database maintained by a global community of contributors and is available under the [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/).

> © OpenStreetMap contributors

## License

MIT © 2026 [Loyal9 LLC](https://loyal9.com)
