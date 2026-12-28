import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import update


def row(hour, price, basis="quote"):
    return {"hour_utc": hour, "trx_per_65000_energy": str(price), "sun_per_energy": str(round(price * 1e6 / 65000, 4)), "basis": basis}


def answer(*points):
    return {"ok": True, "currency": "TRX", "energy": 65000,
            "points": [{"time": time, "priceTrx": price, "sunPerEnergy": 20.0, "basis": "quote"} for time, price in points]}


class NewRows(unittest.TestCase):
    old = [row("2026-12-28T09:00:00Z", 1.4)]
    offered = update.rows_from(answer(("2026-12-28T09:00:00.000Z", 9.9), ("2026-12-28T10:00:00.000Z", 1.5), ("2026-12-28T11:00:00.000Z", 1.6)))

    def added(self, hour, minute):
        return [found["hour_utc"][11:13] for found in update.new_rows(self.old, self.offered, datetime(2026, 12, 28, hour, minute, tzinfo=timezone.utc))]

    def test_a_saved_hour_is_never_offered_again(self):
        self.assertEqual(self.added(13, 0), ["10", "11"])

    def test_an_hour_waits_until_ten_minutes_after_its_end(self):
        self.assertEqual(self.added(12, 9), ["10"])
        self.assertEqual(self.added(12, 10), ["10", "11"])


class Answers(unittest.TestCase):
    def test_a_refusal_and_an_impossible_price_stop_the_update(self):
        for bad in ({"ok": False}, answer(("2026-12-28T10:00:00.000Z", 0)), {**answer(), "energy": 131000}):
            with self.assertRaises(ValueError):
                update.rows_from(bad)


class Numbers(unittest.TestCase):
    rows = [row("2026-12-27T04:00:00Z", 1.0), row("2026-12-27T05:00:00Z", 1.0, "carried"), row("2026-12-27T16:00:00Z", 2.0),
            row("2026-12-28T04:00:00Z", 1.2), row("2026-12-28T16:00:00Z", 2.4)]

    def test_hours_without_a_quote_do_not_count(self):
        self.assertEqual([hour["hour_utc"] for hour in update.by_hour(self.rows)], ["04:00", "16:00"])

    def test_lowest_and_highest_median(self):
        fact = update.facts(self.rows)
        self.assertEqual((fact["low"][0]["median_trx"], fact["high"][0]["median_trx"], fact["high"][0]["quoted_hours"]), ("1.100", "2.200", 2))

    def test_a_half_is_rounded_up(self):
        self.assertEqual([update.rounded(update.Decimal(price)) for price in ("1.5435", "1.8335")], ["1.544", "1.834"])

    def test_missing_hours_are_counted(self):
        self.assertEqual(update.missing_hours(self.rows), 32)

    def test_every_language_shows_equal_numbers(self):
        for text in (write(update.facts(self.rows)) for write in (update.english, update.chinese, update.russian)):
            self.assertIn("1.100 TRX", text)
            self.assertIn("2.200 TRX", text)
        self.assertIn("UTC 16:00（UTC+8 00:00）", update.chinese(update.facts(self.rows)))
        self.assertIn("16:00 UTC (19:00 по UTC+3)", update.russian(update.facts(self.rows)))


class SavedFile(unittest.TestCase):
    rows = update.read_rows(update.HERE / "prices-hourly.csv")

    def test_hours_are_in_order_and_appear_once(self):
        hours = [saved["hour_utc"] for saved in self.rows]
        self.assertEqual(hours, sorted(set(hours)))

    def test_both_price_columns_agree(self):
        for saved in self.rows:
            self.assertAlmostEqual(float(saved["trx_per_65000_energy"]), float(saved["sun_per_energy"]) * 0.065, places=4, msg=saved["hour_utc"])

    def test_building_twice_changes_nothing(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            for file in ("prices-hourly.csv", "README.md", "README.zh-CN.md", "README.ru.md"):
                (folder / file).write_bytes((update.HERE / file).read_bytes())
            update.build(folder)
            first = {file.name: file.read_bytes() for file in folder.iterdir()}
            update.build(folder)
            self.assertEqual(first, {file.name: file.read_bytes() for file in folder.iterdir()})


if __name__ == "__main__":
    unittest.main()
