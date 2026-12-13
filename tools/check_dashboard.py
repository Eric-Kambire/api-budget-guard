"""Smoke-test generated demos in Chrome on a GitHub-hosted Linux runner."""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright


def _check(browser, path, expected_days):
    for width in (375, 1200):
        page = browser.new_page(viewport={"width": width, "height": 900})
        page.goto(Path(path).resolve().as_uri())
        if page.locator(".cap").count() != 3 or page.locator(".day").count() != expected_days:
            raise RuntimeError("Missing budget or daily data")
        if page.evaluate("document.documentElement.scrollWidth > window.innerWidth"):
            raise RuntimeError(f"Dashboard exceeds viewport at {width}px")
        labels = page.locator(".day small:visible").count()
        if not 1 <= labels <= expected_days:
            raise RuntimeError("Missing day labels")
        if expected_days > 14 and width <= 550 and labels == expected_days:
            raise RuntimeError("Dense day labels should thin out at phone width")
        page.screenshot(path=f"dashboard-{expected_days}-{width}.png", full_page=True)
        page.locator("summary").click()
        if page.locator("details tbody tr:visible").count() != expected_days:
            raise RuntimeError("Daily table did not expand")
        page.close()
        print(f"Dashboard passed at {width}px ({expected_days} days)")


def main():
    with sync_playwright() as engine:
        browser = engine.chromium.launch(channel="chrome")
        try:
            _check(browser, Path("sample.html"), 14)
            with TemporaryDirectory() as tmp:
                sample30 = Path(tmp) / "sample30.html"
                subprocess.run([sys.executable, "-I", "-m", "api_budget_guard", "demo",
                                "--html", str(sample30), "--days", "30"], check=True)
                _check(browser, sample30, 30)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
