"""Tk checks use withdrawn windows. No clipboard or scheduling operations."""
import unittest

try:
    import tkinter as tk
except ImportError:
    tk = None


@unittest.skipIf(tk is None, "Tk not installed")
class DesktopCompare(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("Tk display not available")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        from CronExpression_GUI import CronExpressionApp
        self.app = CronExpressionApp(self.root)

    def test_comparison_is_optional_and_keeps_the_generator_unchanged(self):
        self.app._apply_preset("hourly")
        original = self.app.expression.get()
        dialog = self.app._compare()
        dialog.window.withdraw()
        self.assertIs(self.app._compare(), dialog)
        self.assertEqual(dialog.original.get(), original)
        self.assertEqual(dialog.proposed.get(), original)
        dialog.proposed.set("*/15 * * * *")
        dialog.start.set("2027-01-01T09:00")
        dialog.end.set("2027-01-01T10:00")
        dialog.calculate()
        self.assertIn("共同 1", dialog.summary.get())
        self.assertIn("新增 3", dialog.summary.get())
        self.assertIn("09:15:00", dialog.samples.get())
        dialog.proposed.set("bad")
        self.assertEqual(dialog.samples.get(), "")
        dialog.calculate()
        self.assertIn("请检查", dialog.summary.get())
        self.assertEqual(self.app.expression.get(), original)
        dialog.window.destroy()
        other = self.app._compare()
        self.assertIsNot(other, dialog)
        other.window.withdraw()

    def test_split_formats_and_empty_results(self):
        dialog = self.app._compare()
        dialog.window.withdraw()
        dialog.original.set("0 0 29 2 *")
        dialog.proposed.set("0 0 0 1 3 *")
        dialog.start.set("2027-01-01T00:00")
        dialog.end.set("2027-01-02T00:00")
        dialog.calculate()
        self.assertIn("共同 0", dialog.summary.get())
        self.assertIn("没有触发", dialog.samples.get())
        dialog.end.set("2029-01-01T00:00")
        dialog.calculate()
        self.assertIn("366", dialog.summary.get())
        self.assertNotIn("共同", dialog.summary.get())
