===========================
 Entry Point Inspector 0.1
===========================

.. tags:: python entry_point_inspector release

Entry Point Inspector is a tool for looking at the entry point plugins
installed on a system.

For details, see the `home page on PyPI`_ or `GitHub repository`_.

.. _home page on PyPI: https://pypi.python.org/pypi/entry_point_inspector
.. _GitHub repository: https://github.com/dhellmann/entry_point_inspector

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
  +------------+-----------------------------+----------------+---------------------------+-------+
  | Name       | Module                      | Member         | Distribution              | Error |
  +------------+-----------------------------+----------------+---------------------------+-------+
  | epi        | entry_point_inspector.app  | main           | entry-point-inspector     |       |
  +------------+-----------------------------+----------------+---------------------------+-------+

  $ epi ep show console_scripts epi
  +--------------+--------------------------------------------------------------------+
  | Field        | Value                                                              |
  +--------------+--------------------------------------------------------------------+
  | Module       | entry_point_inspector                                             |
  | Member       | app:main                                                           |
  | Distribution | entry_point_inspector                                             |
  | Path         | /path/to/entry_point_inspector.dist-info                            |
  | Error        |                                                                    |
  +--------------+--------------------------------------------------------------------+
