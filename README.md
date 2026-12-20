# Cracker Barrel Store Locations

A dataset of Cracker Barrel restaurant and retail store locations across the United States, including coordinates, addresses, and contact information.

## Data

`data/cracker-barrel.json` contains all scraped store records with the following fields:

- `id`, `name`, `brand`, `type`
- `address`, `city`, `state`, `zip`
- `lat`, `lng`
- `phone`, `store_url`
- `lastUpdated`

The dataset is automatically refreshed on the 1st of every month via GitHub Actions.

## Data Source

Location data is sourced from the official Cracker Barrel store directory:
[shop.crackerbarrel.com/select-stores](https://shop.crackerbarrel.com/select-stores)

## License

MIT © 2026 [Loyal9 LLC](https://loyal9.com)
