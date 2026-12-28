# Method

## Who publishes this

Tronergy, a seller of TRON energy. We have a business interest in this subject.

## What one row is

We save our own quote for 65,000 energy, rented for one hour, every few minutes. One row is the average of the quotes saved in that hour, so it can be a price that nobody saw exactly. Hours are named by their start, in UTC.

| Column | Meaning |
| --- | --- |
| `hour_utc` | Start of the hour |
| `trx_per_65000_energy` | Price in TRX. Bandwidth is not included |
| `sun_per_energy` | The same price for one energy. 1 TRX = 1,000,000 sun |
| `basis` | `quote`: we had a quote in this hour. `carried`: we had none, and the last price is repeated |

Medians, lowest and highest prices use `quote` rows only.

## Where the rows come from

- 17 December 2026, 11:00, to 24 December, 10:00: the file `tronergy-price-hourly.csv` of our dataset [10.5281/zenodo.25615290](https://doi.org/10.5281/zenodo.25615290). This repository continues that series.
- From then on: our public price interface, the address in `update.py`. For the 68 hours that both sources hold, all prices were equal.

The script runs once a day. It takes only hours that ended at least ten minutes ago, adds them at the end and never changes an older row. The history of this repository shows every addition. If the interface cannot be read for more than seven days, the hours stay missing and are counted as missing.

## What the data cannot show

- **The market.** This is one seller. A change can come from the market or from our own pricing.
- **Orders.** A quote is not a purchase. Nothing here says how many orders we had or how fast they arrived.
- **A lasting pattern by hour,** as long as only a few weeks are covered.
- **Your price.** Other amounts and rental times can have another price for one energy.

## Check it

```sh
python3 -m unittest
python3 update.py --build
git diff --exit-code
```

The first command checks the script and the saved file. The second builds all tables again from `prices-hourly.csv`, and the third shows that nothing changed.
