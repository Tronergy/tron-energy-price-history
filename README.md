# TRON energy rental: hourly price history of one seller

[中文](README.zh-CN.md) | [Русский](README.ru.md)

We are [Tronergy](https://tronergy.io/price) and we sell this energy. This is the price that we quoted for 65,000 TRON energy, hour by hour, since 17 December 2026. 65,000 energy covers one USDT (TRC-20) transfer to an address that already holds USDT.

The prices are quotes of one seller. They are not paid orders and not a market average. New hours are added once a day, automatically.

## What the data shows

<!-- numbers:start -->
**Period:** 2026-12-17 11:00 to 2027-01-02 05:00 UTC (start of the first and of the last hour). 379 hours, 364 of them with a quote, 0 missing.

**Lowest median price:** 1.060 TRX, for the hour from 04:00 and from 05:00 UTC, based on 15 days.
**Highest median price:** 1.859 TRX, for the hour from 16:00 UTC, based on 16 days.

### Price by hour of the day

TRX for 65,000 energy, hours with a quote only.

| Hour starts (UTC) | Median | Lowest | Highest | Days |
| --- | ---: | ---: | ---: | ---: |
| 00:00 | 1.421 | 1.176 | 1.544 | 15 |
| 01:00 | 1.414 | 1.059 | 1.524 | 15 |
| 02:00 | 1.284 | 0.981 | 1.314 | 15 |
| 03:00 | 1.284 | 0.981 | 1.314 | 15 |
| 04:00 | 1.060 | 0.914 | 1.184 | 15 |
| 05:00 | 1.060 | 0.914 | 1.184 | 15 |
| 06:00 | 1.248 | 1.060 | 1.314 | 14 |
| 07:00 | 1.248 | 1.060 | 1.314 | 14 |
| 08:00 | 1.420 | 1.160 | 1.450 | 15 |
| 09:00 | 1.420 | 1.046 | 1.450 | 15 |
| 10:00 | 1.450 | 1.189 | 1.710 | 15 |
| 11:00 | 1.518 | 1.176 | 1.710 | 16 |
| 12:00 | 1.659 | 1.330 | 1.853 | 16 |
| 13:00 | 1.509 | 1.306 | 1.853 | 16 |
| 14:00 | 1.710 | 1.371 | 1.994 | 16 |
| 15:00 | 1.789 | 1.326 | 2.029 | 16 |
| 16:00 | 1.859 | 1.540 | 2.133 | 16 |
| 17:00 | 1.840 | 1.306 | 2.133 | 15 |
| 18:00 | 1.710 | 1.509 | 2.029 | 15 |
| 19:00 | 1.710 | 1.436 | 2.029 | 15 |
| 20:00 | 1.613 | 1.355 | 1.934 | 15 |
| 21:00 | 1.613 | 1.306 | 1.934 | 15 |
| 22:00 | 1.450 | 1.160 | 1.834 | 15 |
| 23:00 | 1.450 | 1.160 | 1.834 | 15 |

### The last days

| Day (UTC) | Median | Lowest | Highest | Hours |
| --- | ---: | ---: | ---: | ---: |
| 2026-12-26 | 1.353 | 1.060 | 1.580 | 24 |
| 2026-12-27 | 1.320 | 1.060 | 1.580 | 24 |
| 2026-12-28 | 1.479 | 1.184 | 1.938 | 24 |
| 2026-12-29 | 1.450 | 1.184 | 1.824 | 24 |
| 2026-12-30 | 1.450 | 1.184 | 1.821 | 24 |
| 2026-12-31 | 1.440 | 1.184 | 1.821 | 24 |
| 2027-01-01 | 1.256 | 0.981 | 1.640 | 24 |
| 2027-01-02 | 0.981 | 0.914 | 1.176 | 6 |
<!-- numbers:end -->

A few weeks cannot prove a lasting pattern, and the first weeks here fall into the holidays. Look at the number of days behind each row before you plan around an hour. A past price does not tell the next one.

## Files

| File | Content |
| --- | --- |
| [prices-hourly.csv](prices-hourly.csv) | One row per hour: start of the hour in UTC, TRX for 65,000 energy, sun for one energy, basis |
| [by-hour-of-day.csv](by-hour-of-day.csv) | Median, lowest and highest price for each hour of the day |
| [by-day.csv](by-day.csv) | The same for each day |
| [update.py](update.py) | The script that adds the rows and builds the tables. Python, no packages |
| [METHOD.md](METHOD.md) | Where the numbers come from and what they cannot show |

```python
import csv, urllib.request

url = "https://raw.githubusercontent.com/Tronergy/tron-energy-price-history/main/prices-hourly.csv"
rows = list(csv.DictReader(urllib.request.urlopen(url).read().decode().splitlines()))
print(rows[-1])
```

The last 168 hours are also available as JSON, without an API key:

```sh
curl "https://apiv2.tronergy.io/api/relayer_tron/public/price-history?hours=168&energy=65000"
```

To ask for the price in an AI chat, connect our [MCP server](https://github.com/Tronergy/tron-energy-mcp). It needs no account.

## Compare it with burning TRX

Without energy, the network burns 100 sun for each energy: 6.5 TRX for 65,000. A transfer to an address without USDT needs about twice the energy. Bandwidth is a separate fee.

## How to cite

> Tronergy, "TRON energy rental: hourly price history of one seller", https://github.com/Tronergy/tron-energy-price-history, read on 30 December 2026. These are offers of one seller, not the market price.

Put the day on which you read the data. New rows are added every day, so a table without a date cannot be checked. For an exact state of the file, link to the commit.

## Licence

Data and text: [CC BY 4.0](LICENSE). Credit "Tronergy" with a link to this repository. You may use `update.py` and its test under the same terms.

A wrong number? [Open an issue](https://github.com/Tronergy/tron-energy-price-history/issues).
