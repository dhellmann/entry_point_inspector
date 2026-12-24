## Preparing releases

To prepare a release:

1. Show the user the changes since the last tag and ask for a version number. The project uses semver, so propose a value but ask the user to confirm or give another value.
2. Check out the 'main' branch and tag it with the version.
   - Create an annotated, GPG-signed tag with `git tag -s $version -m "Release $version"`.
3. Push the tag up to the origin repository to trigger the release.

## Running project commands

Use `uv` to run Python project commands. Install the development dependencies
with `uv sync --extra dev`, then run checks with `uv run --locked ruff check
entry_point_inspector`, `uv run --locked pytest entry_point_inspector`, and
`uv build`. Update `uv.lock` with `uv lock` when dependencies change.
