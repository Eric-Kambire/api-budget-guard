<!-- contrib-pipeline:docs-releasing -->
# Release process

Releases are automated through the `publish` workflow.

## Steps

1. Update the version in `pyproject.toml`.
2. Add a section to `CHANGELOG.md` describing the changes.
3. Commit as `chore: release vX.Y.Z` and merge to `main`.
4. Tag the release:

   ```bash
   git tag vX.Y.Z
   git push origin vX.Y.Z
   ```

5. The publish workflow builds the package and uploads it. Verify the
   workflow run under Actions -> publish.

## Versioning

This project follows Semantic Versioning: breaking changes bump MAJOR,
features bump MINOR, fixes bump PATCH.
