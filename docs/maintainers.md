# Maintainer guide

## Verify a release

1. Run the checks in [CONTRIBUTING.md](../CONTRIBUTING.md) from a clean checkout. Review the wheel and source archive. Run the wheel in a clean virtual environment outside the checkout.
2. Confirm that the normalized package name is available or you control it on [PyPI](https://pypi.org/). A missing project page alone does not guarantee availability. If you rename it, update the project metadata, release settings, examples and usage report together.
3. Set up [PyPI Trusted Publishing](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) with the GitHub owner `NewFlipper`, repository `api-budget-guard`, workflow `publish.yml` and environment `pypi`. For a first upload use a pending publisher. Protect the GitHub environment with release-tag rules and review where available. Do not store a long-lived PyPI token.
4. Set the version in `pyproject.toml` and update the changelog. Wait for the checks on the exact commit. Create a matching version tag such as `v0.1.0` on that commit.
5. To authorize publication, run **Publish verified tag** for that tag and enter the identical tag as confirmation. The GitHub CLI alternative is `gh workflow run publish.yml --ref v0.1.0 -f confirm=v0.1.0`. The workflow builds and verifies files in a job separate from the publishing identity. Regular pushes do not upload to PyPI.
6. Verify PyPI metadata and test the pinned version in a new environment. Reference the reviewed commit and checksums in release notes. Never reuse an existing version number.

## Public adoption data

The [public project metrics workflow](https://github.com/NewFlipper/api-budget-guard/actions/workflows/adoption.yml) writes a read-only summary each Monday at 15:17 UTC, on changes to the report, and on manual runs. From a checkout, run `python -m tools.adoption`. This optional command makes read-only requests to GitHub, PyPI and PyPI Stats. No credentials are needed. It never fetches the package itself. It reports the prior 12 months of merged PRs, an estimate of unique outside authors, and PyPI Stats' last-month total if the registry metadata links to this repository. No background collection runs in the library.

Counts are indicators. Deleted accounts, changed associations, service limits, registry lag and bot classification can affect the results. Check the underlying pull requests before relying on the count. Unknown data is marked unavailable. A download is not a unique user. The report does not determine eligibility for any third-party program.
