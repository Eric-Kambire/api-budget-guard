import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from api_budget_guard import Budget
from api_budget_guard.__main__ import main
from api_budget_guard.dashboard import render


class CliTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "ledger.sqlite3"
        self.html = self.db.with_suffix(".html")

    def cli(self, *args):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(io.StringIO()):
            main(["--db", str(self.db), *args])
        return output.getvalue().strip()

    def test_demo(self):
        text = self.cli("demo", "--html", str(self.html))
        self.assertIn("Blocked before dispatch", text)
        self.assertIn("$1.45 available [ALERT]", text)
        self.assertFalse(self.db.exists())
        self.assertIn("Demo data", self.html.read_text(encoding="utf-8"))

    def test_lifecycle(self):
        self.cli("init", "--monthly", "25", "--daily", "2")
        t = self.cli("reserve", "1.50", "--key", "demo", "--label", "Agent")
        self.assertIn(t, self.cli("pending"))
        self.assertIn("[ALERT]", self.cli("status", "--alert", "75"))
        self.cli("settle", t, "1")
        info = json.loads(self.cli("status", "--json"))
        self.assertEqual(info[0]["spent"], 1_000_000)
        self.assertEqual(info[1]["remaining"], 24_000_000)
        self.cli("cancel", self.cli("reserve", "0.25"))
        self.assertEqual(self.cli("pending"), "")
        self.cli("dashboard", str(self.html))
        html = self.html.read_text(encoding="utf-8")
        self.assertIn("Agent", html)
        self.assertIn("$24.00", html)
        with self.assertRaises(SystemExit):
            self.cli("dashboard", str(self.html))
        self.assertEqual(html, self.html.read_text(encoding="utf-8"))

    def test_errors(self):
        with self.assertRaises(SystemExit):
            self.cli("status")
        self.assertFalse(self.db.exists())
        self.cli("init", "--monthly", "0")
        for cmd in (("init", "--monthly", "20"), ("reserve", "1"), ("cancel", "bogus")):
            with self.assertRaises(SystemExit) as err:
                self.cli(*cmd)
            self.assertEqual(err.exception.code, 2)

    def test_dashboard_escapes_labels(self):
        b = Budget(self.db, monthly_limit=100)
        self.assertIn("No requests", render(b))
        b.reserve(100, label="<script>alert(1)</script>")
        html = render(b)
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("Limit reached", html)
        self.assertNotIn("https://", html)
