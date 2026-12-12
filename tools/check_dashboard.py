"""Smoke-test a generated demo in Chrome on a GitHub-hosted Linux runner."""
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as engine:
        browser = engine.chromium.launch(channel="chrome")
        try:
            for width in (375, 1200):
                page = browser.new_page(viewport={"width": width, "height": 900})
                page.goto(Path("sample.html").resolve().as_uri())
                if page.locator(".cap").count() != 3 or page.locator(".day").count() != 14:
                    raise RuntimeError("Missing budget or daily data")
                if page.evaluate("document.documentElement.scrollWidth > window.innerWidth"):
                    raise RuntimeError(f"Dashboard exceeds viewport at {width}px")
                page.screenshot(path=f"dashboard-{width}.png", full_page=True)
                page.locator("summary").click()
                if page.locator("details tbody tr:visible").count() != 14:
                    raise RuntimeError("Daily table did not expand")
                page.close()
                print(f"Dashboard passed at {width}px")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
