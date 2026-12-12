"""Read public aggregate project metrics without downloading package artifacts."""
import json
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

REPO = "NewFlipper/api-budget-guard"
PACKAGE = "api-budget-guard"


def get(url):
    req = Request(url, headers={"User-Agent": "api-budget-guard-maintainer/0.1"})
    with urlopen(req, timeout=10) as response:
        return json.load(response)


def last_year(now):
    try:
        return now.replace(year=now.year - 1)
    except ValueError:  # Leap day
        return now.replace(year=now.year - 1, day=28)


def contributors(now):
    cutoff = last_year(now)
    external = set()
    merged = 0
    for page in range(1, 21):
        rows = get(f"https://api.github.com/repos/{REPO}/pulls?state=closed"
                   f"&sort=updated&direction=desc&per_page=100&page={page}")
        for row in rows:
            if not row["merged_at"]:
                continue
            stamp = datetime.fromisoformat(row["merged_at"].replace("Z", "+00:00"))
            if not cutoff <= stamp <= now:
                continue
            merged += 1
            user = row.get("user") or {}
            if (user.get("type") == "User"
                    and user["login"].casefold() != REPO.split("/")[0].casefold()
                    and row.get("author_association") not in {"MEMBER", "OWNER", "COLLABORATOR"}):
                external.add(user["id"])
        if len(rows) < 100 or rows[-1]["updated_at"] < cutoff.strftime("%Y-%m-%dT%H:%M:%SZ"):
            return {"merged_prs": merged, "estimated_external_authors": len(external)}
    raise ValueError("Pagination limit reached, totals unavailable")


def downloads():
    # Avoid attributing a similarly named third-party package to this repository.
    info = get(f"https://pypi.org/pypi/{PACKAGE}/json")["info"]
    urls = (info.get("project_urls") or {}).values()
    if not any(link.lower().rstrip("/") == f"https://github.com/{REPO}".lower() for link in urls):
        raise ValueError("PyPI metadata does not reference this project")
    return get(f"https://pypistats.org/api/packages/{PACKAGE}/recent")["data"]["last_month"]


def main():
    now = datetime.now(timezone.utc)
    result = {"as_of": now.isoformat(), "repository": REPO}
    for key, read in (("github_last_12_months", lambda: contributors(now)),
                      ("pypistats_last_month", downloads)):
        try:
            result[key] = read()
        except (HTTPError, URLError, OSError, ValueError, KeyError, TypeError) as exc:
            result[key] = {"unavailable": str(exc)}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
