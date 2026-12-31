import unittest

from cron_core import build_cron


class BuildCronTests(unittest.TestCase):
    def test_wildcard_expression(self) -> None:
        self.assertEqual(build_cron(["*"] * 6), "* * * * * *")

    def test_concrete_expression(self) -> None:
        self.assertEqual(build_cron(["0", "30", "8", "1", "6", "1"]), "0 30 8 1 6 1")

    def test_rejects_out_of_range_value(self) -> None:
        with self.assertRaises(ValueError):
            build_cron(["60", "0", "0", "1", "1", "1"])

    def test_requires_six_fields(self) -> None:
        with self.assertRaises(ValueError):
            build_cron(["*"] * 5)

    def test_weekday_range_and_named_schedules(self):
        from cron_core import PRESETS
        self.assertEqual(build_cron(PRESETS["weekdays"]), "0 0 9 * * 1-5")
        self.assertEqual(build_cron(PRESETS["hourly"]), "0 0 * * * *")
        self.assertEqual(build_cron(PRESETS["daily"]), "0 0 9 * * *")
        self.assertEqual(build_cron(PRESETS["minute"]), "0 * * * * *")

    def test_accepts_only_ordered_ascii_weekday_ranges(self):
        self.assertEqual(build_cron(["*"] * 5 + ["0-6"]), "* * * * * 0-6")
        for invalid in ("5-1", "0-8", "1-", "1-2-3", "７", "²"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                build_cron(["*"] * 5 + [invalid])
        with self.assertRaises(ValueError):
            build_cron(["59-60"] + ["*"] * 5)
        self.assertEqual(build_cron(["0-5"] + ["*"] * 5), "0-5 * * * * *")


if __name__ == "__main__":
    unittest.main()
