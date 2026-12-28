"""Adds the finished hours that are missing to prices-hourly.csv and rebuilds the tables made from it.

Only the standard library. Old rows are never changed.

  python3 update.py          read the public price interface, add rows, rebuild
  python3 update.py --build  rebuild the tables from prices-hourly.csv only, without a network
"""
import csv
import json
import statistics
import sys
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = "https://apiv2.tronergy.io/api/relayer_tron/public/price-history?hours=168&energy=65000"
COLUMNS = ["hour_utc", "trx_per_65000_energy", "sun_per_energy", "basis"]
STAMP = "%Y-%m-%dT%H:%M:%SZ"
SETTLE = timedelta(minutes=10)
START, END = "<!-- numbers:start -->", "<!-- numbers:end -->"


def moment(text):
    return datetime.strptime(text, STAMP).replace(tzinfo=timezone.utc)


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def write_rows(path, columns, rows):
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def rows_from(answer):
    if not answer.get("ok") or answer.get("currency") != "TRX" or answer.get("energy") != 65000:
        raise ValueError("the interface did not answer with TRX prices for 65,000 energy")
    rows = []
    for point in answer["points"]:
        hour = datetime.fromisoformat(point["time"].replace("Z", "+00:00")).strftime(STAMP)
        if not 0 < point["priceTrx"] < 100:
            raise ValueError(f"impossible price in {hour}: {point['priceTrx']}")
        rows.append(dict(zip(COLUMNS, (hour, str(point["priceTrx"]), str(point["sunPerEnergy"]), point["basis"]))))
    return rows


def new_rows(old, offered, now):
    """Hours after the last saved one that ended at least ten minutes ago, so no average is still moving."""
    last = max((row["hour_utc"] for row in old), default="")
    return sorted((row for row in offered if row["hour_utc"] > last and moment(row["hour_utc"]) + timedelta(hours=1) + SETTLE <= now),
                  key=lambda row: row["hour_utc"])


def quoted(rows):
    return [row for row in rows if row["basis"] == "quote"]


def rounded(price):
    return str(price.quantize(Decimal("0.001"), ROUND_HALF_UP))


def summary(prices):
    return {"quoted_hours": len(prices), "median_trx": rounded(statistics.median(prices)),
            "min_trx": rounded(min(prices)), "max_trx": rounded(max(prices))}


def grouped(rows, name, key):
    groups = defaultdict(list)
    for row in quoted(rows):
        groups[key(row["hour_utc"])].append(Decimal(row["trx_per_65000_energy"]))
    return [{name: group, **summary(prices)} for group, prices in sorted(groups.items())]


def by_hour(rows):
    return grouped(rows, "hour_utc", lambda stamp: stamp[11:16])


def by_day(rows):
    return grouped(rows, "day_utc", lambda stamp: stamp[:10])


def missing_hours(rows):
    span = moment(rows[-1]["hour_utc"]) - moment(rows[0]["hour_utc"])
    return int(span.total_seconds() // 3600) + 1 - len(rows)


def facts(rows):
    hours = by_hour(rows)
    prices = [float(hour["median_trx"]) for hour in hours]
    pick = lambda price: [hour for hour in hours if float(hour["median_trx"]) == price]
    return {"first": rows[0]["hour_utc"], "last": rows[-1]["hour_utc"], "rows": len(rows), "quoted": len(quoted(rows)),
            "missing": missing_hours(rows), "low": pick(min(prices)), "high": pick(max(prices)), "hours": hours, "days": by_day(rows)}


def names(hours, shift=0):
    return [f"{(int(hour['hour_utc'][:2]) + shift) % 24:02d}:00" for hour in hours]


def spread(hours):
    counts = sorted({hour["quoted_hours"] for hour in hours})
    return str(counts[0]) if len(counts) == 1 else f"{counts[0]}-{counts[-1]}"


def shown(stamp):
    return f"{stamp[:10]} {stamp[11:16]}"


def table(header, rows):
    lines = [header, ["---"] + ["---:"] * (len(header) - 1)] + rows
    return "\n".join("| " + " | ".join(str(cell) for cell in line) + " |" for line in lines)


def english(fact):
    hours = [[hour["hour_utc"], hour["median_trx"], hour["min_trx"], hour["max_trx"], hour["quoted_hours"]] for hour in fact["hours"]]
    days = [[day["day_utc"], day["median_trx"], day["min_trx"], day["max_trx"], day["quoted_hours"]] for day in fact["days"][-8:]]
    return f"""**Period:** {shown(fact['first'])} to {shown(fact['last'])} UTC (start of the first and of the last hour). {fact['rows']} hours, {fact['quoted']} of them with a quote, {fact['missing']} missing.

**Lowest median price:** {fact['low'][0]['median_trx']} TRX, for the hour from {' and from '.join(names(fact['low']))} UTC, based on {spread(fact['low'])} days.
**Highest median price:** {fact['high'][0]['median_trx']} TRX, for the hour from {' and from '.join(names(fact['high']))} UTC, based on {spread(fact['high'])} days.

### Price by hour of the day

TRX for 65,000 energy, hours with a quote only.

{table(['Hour starts (UTC)', 'Median', 'Lowest', 'Highest', 'Days'], hours)}

### The last days

{table(['Day (UTC)', 'Median', 'Lowest', 'Highest', 'Hours'], days)}"""


def chinese(fact):
    hours = [[hour["hour_utc"], names([hour], 8)[0], hour["median_trx"], hour["min_trx"], hour["max_trx"], hour["quoted_hours"]] for hour in fact["hours"]]
    days = [[day["day_utc"], day["median_trx"], day["min_trx"], day["max_trx"], day["quoted_hours"]] for day in fact["days"][-8:]]
    both = lambda group: f"UTC {'、'.join(names(group))}（UTC+8 {'、'.join(names(group, 8))}）"
    return f"""**数据范围：** UTC {shown(fact['first'])} 至 {shown(fact['last'])}（首个和最后一个小时的开始时间）。共 {fact['rows']} 个小时，其中 {fact['quoted']} 个小时有报价，缺失 {fact['missing']} 个小时。

**价格中位数最低的时段：** {both(fact['low'])}开始的一小时，{fact['low'][0]['median_trx']} TRX，依据 {spread(fact['low'])} 天的数据。
**价格中位数最高的时段：** {both(fact['high'])}开始的一小时，{fact['high'][0]['median_trx']} TRX，依据 {spread(fact['high'])} 天的数据。

### 一天中各小时的价格

65,000 能量的价格，单位 TRX，只统计有报价的小时。

{table(['开始时间（UTC）', '开始时间（UTC+8）', '中位数', '最低', '最高', '天数'], hours)}

### 最近几天

{table(['日期（UTC）', '中位数', '最低', '最高', '小时数'], days)}"""


def russian(fact):
    hours = [[hour["hour_utc"], names([hour], 3)[0], names([hour], 5)[0], hour["median_trx"], hour["min_trx"], hour["max_trx"], hour["quoted_hours"]] for hour in fact["hours"]]
    days = [[day["day_utc"], day["median_trx"], day["min_trx"], day["max_trx"], day["quoted_hours"]] for day in fact["days"][-8:]]
    both = lambda group: f"{' и '.join(names(group))} UTC ({' и '.join(names(group, 3))} по UTC+3)"
    return f"""**Период:** с {shown(fact['first'])} по {shown(fact['last'])} UTC (начало первого и последнего часа). Часов всего: {fact['rows']}, с предложением цены: {fact['quoted']}, пропущено: {fact['missing']}.

**Самая низкая медиана:** {fact['low'][0]['median_trx']} TRX, час с началом в {both(fact['low'])}. Дней в расчёте: {spread(fact['low'])}.
**Самая высокая медиана:** {fact['high'][0]['median_trx']} TRX, час с началом в {both(fact['high'])}. Дней в расчёте: {spread(fact['high'])}.

### Цена по часам суток

TRX за 65 000 энергии, только часы с предложением цены.

{table(['Начало часа (UTC)', 'UTC+3', 'UTC+5', 'Медиана', 'Минимум', 'Максимум', 'Дней'], hours)}

### Последние дни

{table(['День (UTC)', 'Медиана', 'Минимум', 'Максимум', 'Часов'], days)}"""


def with_numbers(text, numbers):
    before, rest = text.split(START)
    return f"{before}{START}\n{numbers}\n{END}{rest.split(END)[1]}"


def build(folder):
    rows = read_rows(folder / "prices-hourly.csv")
    columns = ["quoted_hours", "median_trx", "min_trx", "max_trx"]
    write_rows(folder / "by-hour-of-day.csv", ["hour_utc"] + columns, by_hour(rows))
    write_rows(folder / "by-day.csv", ["day_utc"] + columns, by_day(rows))
    for name, write in (("README.md", english), ("README.zh-CN.md", chinese), ("README.ru.md", russian)):
        page = folder / name
        page.write_text(with_numbers(page.read_text(encoding="utf-8"), write(facts(rows))), encoding="utf-8")


def fetch():
    request = urllib.request.Request(SOURCE, headers={"User-Agent": "tron-energy-price-history"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def main(arguments):
    if "--build" not in arguments:
        path = HERE / "prices-hourly.csv"
        old = read_rows(path)
        added = new_rows(old, rows_from(fetch()), datetime.now(timezone.utc))
        with open(path, "a", newline="", encoding="utf-8") as file:
            csv.DictWriter(file, COLUMNS, lineterminator="\n").writerows(added)
        print(f"{len(added)} hours added")
    build(HERE)


if __name__ == "__main__":
    main(sys.argv[1:])
