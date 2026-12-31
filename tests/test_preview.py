from datetime import datetime
from pathlib import Path
import subprocess
import sys
import unittest

import cron_core as cron


class SchedulePreview(unittest.TestCase):
    def preview(self, expr, start, count=3):
        return [t.isoformat(" ") for t in cron.next_runs(expr, datetime.fromisoformat(start), count)]

    def test_year_boundary_and_strictly_after(self):
        self.assertEqual(self.preview("* * * * * *", "2026-12-31 23:59:58.5"), [
            "2026-12-31 23:59:59", "2027-01-01 00:00:00", "2027-01-01 00:00:01"])

    def test_presets_do_not_fire_at_each_second_in_standard_mode(self):
        expr = cron.build_cron(cron.PRESETS["weekdays"][1:], standard=True)
        self.assertEqual(expr, "0 9 * * 1-5")
        self.assertEqual(self.preview(expr, "2026-12-31 09:00:00", 2), [
            "2027-01-01 09:00:00", "2027-01-04 09:00:00"])

    def test_leap_day_across_century_and_impossible_dates(self):
        self.assertEqual(self.preview("0 9 29 2 *", "2096-02-29 09:00:00", 1),
                         ["2104-02-29 09:00:00"])
        with self.assertRaisesRegex(ValueError, "date"):
            self.preview("0 9 31 4 *", "2026-01-01")

    def test_lists_steps_and_duplicate_sundays(self):
        self.assertEqual(self.preview("0,30 */20 9-10 * * 0,7", "2026-12-26 10:00"), [
            "2026-12-27 09:00:00", "2026-12-27 09:00:30", "2026-12-27 09:20:00"])
        self.assertEqual(self.preview("0 30 22 * * 7", "2026-12-27 22:30", 1),
                         ["2027-01-03 22:30:00"])

    def test_weekday_or_calendar_day_when_both_restricted(self):
        self.assertEqual(self.preview("0 8 1 * 1", "2026-12-29", 2), [
            "2027-01-01 08:00:00", "2027-01-04 08:00:00"])

    def test_invalid_fields_do_not_hang(self):
        for expr in ["*/0 * * * *", "0,,1 * * * *", "0 12-3 * * *", "0 9 0 * *",
                     "0 10 * * 8", "0 0 */-1 * *", "2/3 * * * *", "0 9 * * ０"]:
            with self.subTest(expr=expr), self.assertRaises(ValueError):
                self.preview(expr, "2026-01-01")
        for count in (0, 101):
            with self.assertRaises(ValueError):
                self.preview("* * * * *", "2026-01-01", count)

    def test_cli_deterministic_reference(self):
        command = [sys.executable, str(Path(cron.__file__)), "--preset", "hourly",
                   "--standard", "--next", "2", "--after", "2026-12-31T23:01"]
        result = subprocess.run(command, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "0 * * * *", "2027-01-01 00:00:00", "2027-01-01 01:00:00"])
