## Preparing releases

To prepare a release:

1. Show the user the changes since the last tag and ask for a version number. The project uses semver, so propose a value but ask the user to confirm or give another value.
2. Check out the 'main' branch and tag it with the version.
   - Create an annotated, GPG-signed tag with `git tag -s $version -m "Release $version"`.
3. Push the tag up to the origin repository to trigger the release.

## Running project commands

Use `uv` to run Python project commands. For example, run tests with
`uv run pytest` and update the dependency lockfile with `uv lock`.
