=======================
 Entry Point Inspector
=======================

Entry Point Inspector is a tool for looking at the entry point plugins
installed on a system.

Commands
========

================  =================================================
Name              Description
================  =================================================
ep show           Shows the details for a single entry point.
group list        Shows the groups for which plugins are available.
group show        Shows the members of a specific group.
================  =================================================

Examples
========

::

  $ epi group list
  +--------------------------+
  | Name                     |
  +--------------------------+
  | console_scripts          |
  | distutils.commands       |
  | distutils.setup_keywords |
  | egg_info.writers         |
  | setuptools.file_finders  |
  | setuptools.installation  |
  +--------------------------+

  $ epi group show console_scripts
  +------+-----------------------+-------+---------------------------+-------+
  | Name | Module                | Member| Distribution              | Error |
  +------+-----------------------+-------+---------------------------+-------+
  | epi  | entry_point_inspector | main  | entry-point-inspector     |       |
  +------+-----------------------+-------+---------------------------+-------+

  $ epi ep show console_scripts epi
  Field          Value
  -----          -----
  Module         entry_point_inspector.app
  Member         main
  Distribution   entry-point-inspector
  Path           /Users/dhellmann/Devel/entry_point_inspector
  Error

See Also
========

* `stevedore`_

.. _stevedore: https://pypi.python.org/pypi/stevedore

Development
===========

Install `uv`_, then create the development environment and install its
dependencies with:

::

  $ uv sync --extra dev

Run the checks with:

::

  $ uv run --locked ruff check entry_point_inspector
  $ uv run --locked ruff format --check entry_point_inspector
  $ uv run --locked pytest entry_point_inspector
  $ uv build
  $ uv run --locked twine check dist/*.tar.gz
  $ uv run --locked check-python-versions --only pyproject.toml

.. _uv: https://docs.astral.sh/uv/
