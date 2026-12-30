# TRON energy rental: hourly price history of one seller

[中文](README.zh-CN.md) | [Русский](README.ru.md)

We are [Tronergy](https://tronergy.io/price) and we sell this energy. This is the price that we quoted for 65,000 TRON energy, hour by hour, since 17 December 2026. 65,000 energy covers one USDT (TRC-20) transfer to an address that already holds USDT.

The prices are quotes of one seller. They are not paid orders and not a market average. New hours are added once a day, automatically.

## What the data shows

<!-- numbers:start -->
**Period:** 2026-12-17 11:00 to 2026-12-30 05:00 UTC (start of the first and of the last hour). 307 hours, 292 of them with a quote, 0 missing.

**Lowest median price:** 1.107 TRX, for the hour from 04:00 and from 05:00 UTC, based on 12 days.
**Highest median price:** 2.038 TRX, for the hour from 16:00 UTC, based on 13 days.

### Price by hour of the day

TRX for 65,000 energy, hours with a quote only.

| Hour starts (UTC) | Median | Lowest | Highest | Days |
| --- | ---: | ---: | ---: | ---: |
| 00:00 | 1.423 | 1.290 | 1.544 | 12 |
| 01:00 | 1.419 | 1.160 | 1.524 | 12 |
| 02:00 | 1.284 | 1.160 | 1.314 | 12 |
| 03:00 | 1.284 | 1.160 | 1.314 | 12 |
| 04:00 | 1.107 | 1.030 | 1.184 | 12 |
| 05:00 | 1.107 | 1.030 | 1.184 | 12 |
| 06:00 | 1.212 | 1.089 | 1.314 | 11 |
| 07:00 | 1.212 | 1.089 | 1.314 | 11 |
| 08:00 | 1.420 | 1.160 | 1.450 | 12 |
| 09:00 | 1.420 | 1.160 | 1.450 | 12 |
| 10:00 | 1.618 | 1.290 | 1.710 | 12 |
| 11:00 | 1.615 | 1.290 | 1.710 | 13 |
| 12:00 | 1.810 | 1.443 | 1.853 | 13 |
| 13:00 | 1.810 | 1.479 | 1.853 | 13 |
| 14:00 | 1.934 | 1.479 | 1.994 | 13 |
| 15:00 | 1.873 | 1.479 | 2.029 | 13 |
| 16:00 | 2.038 | 1.540 | 2.133 | 13 |
| 17:00 | 1.971 | 1.550 | 2.133 | 12 |
| 18:00 | 1.919 | 1.509 | 2.029 | 12 |
| 19:00 | 1.919 | 1.485 | 2.029 | 12 |
| 20:00 | 1.757 | 1.355 | 1.934 | 12 |
| 21:00 | 1.757 | 1.355 | 1.934 | 12 |
| 22:00 | 1.627 | 1.160 | 1.834 | 12 |
| 23:00 | 1.627 | 1.160 | 1.834 | 12 |

### The last days

| Day (UTC) | Median | Lowest | Highest | Hours |
| --- | ---: | ---: | ---: | ---: |
| 2026-12-23 | 1.713 | 1.154 | 2.103 | 24 |
| 2026-12-24 | 1.723 | 1.154 | 2.133 | 24 |
| 2026-12-25 | 1.613 | 1.184 | 2.076 | 24 |
| 2026-12-26 | 1.353 | 1.060 | 1.580 | 24 |
| 2026-12-27 | 1.320 | 1.060 | 1.580 | 24 |
| 2026-12-28 | 1.479 | 1.184 | 1.938 | 24 |
| 2026-12-29 | 1.450 | 1.184 | 1.824 | 24 |
| 2026-12-30 | 1.314 | 1.184 | 1.444 | 6 |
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
