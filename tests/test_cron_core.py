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


if __name__ == "__main__":
    unittest.main()
