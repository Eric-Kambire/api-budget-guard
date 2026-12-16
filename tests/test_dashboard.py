import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from api_budget_guard import Budget
from api_budget_guard.dashboard import render

HOSTILE = [
    "<script>alert(1)</script>",
    '"><img src=x onerror=alert(1)>',
    "</td></tr><tr><td>injected",
]


class DashboardEscapingTests(unittest.TestCase):
    """Labels are user-controlled (`reserve --label ...`) and must never reach the HTML raw (#37)."""

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.b = Budget(Path(folder.name) / "local.db", monthly_limit=1000)
        clock = patch.object(Budget, "_today", return_value=date(2026, 12, 12))
        clock.start()
        self.addCleanup(clock.stop)

    def test_hostile_labels_are_escaped_in_the_dashboard(self):
        for label in HOSTILE:
            self.b.settle(self.b.reserve(10, label=label), 5)
        html = render(self.b)
        for label in HOSTILE:
            self.assertNotIn(label, html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)
        self.assertIn("&quot;&gt;&lt;img src=x onerror=alert(1)&gt;", html)
        self.assertNotIn("<script>", html)
        self.assertNotIn("<img", html)


if __name__ == "__main__":
    unittest.main()
