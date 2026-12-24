import logging
from importlib.metadata import distributions, entry_points

import click

LOG = logging.getLogger(__name__)


def _echo_table(headers, rows):
    widths = [
        max(len(str(row[column])) for row in rows) if rows else 0
        for column in range(len(headers))
    ]
    widths = [max(width, len(header)) for width, header in zip(widths, headers)]
    click.echo("  ".join(header.ljust(width) for header, width in zip(headers, widths)))
    click.echo("  ".join("-" * width for width in widths))
    for row in rows:
        click.echo(
            "  ".join(str(value).ljust(width) for value, width in zip(row, widths))
        )


def _split_entry_point_value(value):
    if ":" in value:
        module_name, attr = value.split(":", 1)
    elif "." in value:
        module_name, _, attr = value.rpartition(".")
    else:
        module_name = value
        attr = ""
    return module_name, attr.split()[0] if attr else ""


@click.group()
def group():
    """Commands for entry-point groups."""


@group.command("list")
def group_list():
    """Show the groups for which entry points are available."""
    names = set()
    for dist in distributions():
        LOG.debug('checking distribution "%s"', dist.metadata["Name"])
        if dist.entry_points:
            for ep in dist.entry_points:
                names.add(ep.group)
    _echo_table(("Name",), [(name,) for name in sorted(names)])


@group.command("show")
@click.argument("group_name")
def group_show(group_name):
    """Show the members of a specific entry-point group."""
    rows = []
    eps = entry_points(group=group_name)
    for ep in eps:
        try:
            ep.load()
        except Exception as err:  # noqa: BLE001
            load_error = str(err)
        else:
            load_error = ""
        module_name, attr = _split_entry_point_value(ep.value)
        rows.append(
            (
                ep.name,
                module_name,
                attr,
                ep.dist.metadata["Name"] if ep.dist else "unknown",
                load_error,
            )
        )
    _echo_table(
        ("Name", "Module", "Member", "Distribution", "Error"),
        rows,
    )
