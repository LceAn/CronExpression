"""Calendar invariants for wall-clock schedule comparisons."""
from datetime import datetime, timedelta
import json
from pathlib import Path
import subprocess
import sys
import unittest

import cron_core as cron

START = datetime(2027, 1, 1, 9)
END = START + timedelta(hours=1)


class ScheduleDiff(unittest.TestCase):
    def test_sparse_day_filter_can_skip_more_than_eight_years(self):
        # Wildcard step 7 selects Sunday as both 0 and 7. Both fields must match.
        times = cron.next_runs("0 9 29 2 */7", datetime(2032, 2, 29, 9), 3)
        self.assertEqual(times, [datetime(y, 2, 29, 9) for y in (2060, 2088, 2128)])

    def test_legacy_rule_does_not_change_for_restricted_days(self):
        actual = cron.preview("0 8 1 * 1", datetime(2026, 12, 31), 2)
        self.assertEqual(actual["dayRule"], "either")
        self.assertEqual(actual["fields"], 5)
        self.assertEqual(actual["runs"], ["2027-01-01T08:00:00", "2027-01-04T08:00:00"])
        self.assertEqual(cron.preview("0 8 * * 1", START, 1)["dayRule"], "both")

    def test_exact_counts_and_distinct_preview(self):
        report = cron.compare_runs("*/15 * * * *", "0 */20 * * * *", START, END, 2)
        self.assertEqual((report["before"], report["afterChange"]), (4, 3))
        self.assertEqual(report["shared"], {"count": 1, "samples": ["2027-01-01T10:00:00"]})
        self.assertEqual(report["added"], {"count": 2, "samples": ["2027-01-01T09:20:00",
                                                                   "2027-01-01T09:40:00"]})
        self.assertEqual(report["removed"], {"count": 3, "samples": ["2027-01-01T09:15:00",
                                                                     "2027-01-01T09:30:00"]})

    def test_full_leap_year_dense_schedule_counts_without_expanding_the_year(self):
        after = datetime(2027, 12, 31, 23, 59, 59)
        report = cron.compare_runs("* * * * * *", "* * * * *", after, after + timedelta(days=366), 1)
        self.assertEqual(report["before"], 31_622_400)
        self.assertEqual(report["afterChange"], 527_040)
        self.assertEqual(report["removed"]["count"], 31_095_360)
        self.assertEqual(report["shared"]["samples"], ["2028-01-01T00:00:00"])
        self.assertEqual(report["added"]["count"], 0)

    def test_bounds_across_midnight_with_nonzero_microseconds(self):
        after = datetime(2028, 2, 28, 23, 59, 58, 500000)
        report = cron.compare_runs("* * * * * *", "0 0 29 2 *", after, after + timedelta(seconds=2))
        self.assertEqual(report["before"], 2)
        self.assertEqual(report["removed"]["samples"], ["2028-02-28T23:59:59"])
        self.assertEqual(report["shared"]["samples"], ["2028-02-29T00:00:00"])
        end = datetime(9999, 12, 31, 23, 59, 59)
        self.assertEqual(cron.compare_runs("* * * * * *", "1 * * * *", end - timedelta(seconds=1), end)["before"], 1)

    def test_calendar_day_semantics_are_per_side(self):
        start = datetime(2027, 1, 1)
        for old, new in [("0 8 1 * 1", "0 8 * * 1"), ("0 8 * * 0", "0 0 8 * * 7"),
                         ("0 9 */2 * 1", "0 3,9 * * 1-5"), ("0 0 1 1 *", "0 0 3 1 *")]:
            end = start + timedelta(days=29)
            sets = [{x.isoformat() for x in cron.next_runs(expr, start, 65) if x <= end} for expr in (old, new)]
            report = cron.compare_runs(old, new, start, end, 20)
            a, b = sets
            for label, values in [("removed", a - b), ("added", b - a), ("shared", a & b)]:
                self.assertEqual(report[label], {"count": len(values), "samples": sorted(values)[:20]})

    def test_invalid_bounds_and_count(self):
        offset = datetime.fromisoformat("2027-01-01T10:00:00+01:00")
        for begin, end, count in [(START, START, 1), (END, START, 1), (START, offset, 1),
                                  (START, START + timedelta(days=367), 1), (START, END, 0),
                                  (START, END, True), (START, END, 21)]:
            with self.assertRaises(ValueError):
                cron.compare_runs("* * * * *", "* * * * *", begin, end, count)
        with self.assertRaises(ValueError):
            cron.preview("0 0 * * *", START, True)
        with self.assertRaises(ValueError):
            cron.compare_runs("0 0 * * *", "0 0 31 2 *", START, END)

    def test_short_window_has_zero_matches_without_becoming_a_validation_error(self):
        result = cron.compare_runs("0 0 29 2 *", "0 0 31 12 *", START, END)
        self.assertEqual(result["before"], 0)
        self.assertEqual(result["shared"], {"count": 0, "samples": []})

    def test_cli_explicit_window_and_json(self):
        root = [sys.executable, str(Path(cron.__file__)), "--expression", "*/15 * * * *",
                "--after", START.isoformat(), "--json"]
        args = ["--compare", "0 */20 * * * *", "--until", END.isoformat()]
        cmd = subprocess.run(root + args, capture_output=True, text=True)
        self.assertEqual(cmd.returncode, 0, cmd.stderr)
        self.assertEqual(json.loads(cmd.stdout), cron.compare_runs(root[3], args[1], START, END))
        cmd = subprocess.run(root + ["--next", "2"], capture_output=True, text=True)
        self.assertEqual(json.loads(cmd.stdout), cron.preview(root[3], START, 2))
        for invalid in [args[:2], ["--until", END.isoformat()], args + ["--next", "3"]]:
            self.assertEqual(subprocess.run(root + invalid, capture_output=True).returncode, 2)
