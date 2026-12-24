#!/bin/sh
set -eu

uv build
uv run --extra dev --locked twine check dist/*.tar.gz
uv run --extra dev --locked check-python-versions --only pyproject.toml
