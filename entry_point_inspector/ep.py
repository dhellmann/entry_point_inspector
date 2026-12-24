import logging
import sys
import traceback
from importlib.metadata import distributions, entry_points

import click

LOG = logging.getLogger(__name__)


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
def ep():
    """Commands for individual entry points."""


@ep.command("show")
@click.argument("group_name")
@click.argument("name")
@click.option(
    "--distribution",
    default=None,
    help="The distribution name if the entry-point name is not unique.",
)
def ep_show(group_name, name, distribution):
    """Show details for a single entry point."""
    if distribution:
        LOG.debug(
            "Loading %s from %s using distribution %s",
            name,
            group_name,
            distribution,
        )
        entry_point = None
        requested_name = distribution.split("==", 1)[0]
        for dist in distributions():
            if dist.metadata["Name"] == requested_name:
                for candidate in dist.entry_points:
                    if candidate.group == group_name and candidate.name == name:
                        entry_point = candidate
                        break
                if entry_point:
                    break
        if not entry_point:
            raise click.ClickException(
                f"Could not find {name!r} in {group_name!r} "
                f"from distribution {distribution!r}"
            )
    else:
        LOG.debug("Looking for %s in group %s", name, group_name)
        eps = entry_points(group=group_name, name=name)
        try:
            entry_point = next(iter(eps))
        except StopIteration:
            raise click.ClickException(
                f"Could not find {name!r} in {group_name!r}"
            ) from None

    try:
        entry_point.load()
    except Exception:  # noqa: BLE001
        error = "".join(traceback.format_exception(*sys.exc_info())).rstrip()
    else:
        error = ""

    module_name, attr = _split_entry_point_value(entry_point.value)

    dist_name = entry_point.dist.metadata["Name"] if entry_point.dist else "unknown"
    dist_location = (
        getattr(entry_point.dist, "_path", "unknown") if entry_point.dist else "unknown"
    )

    rows = (
        ("Module", module_name),
        ("Member", attr),
        ("Distribution", dist_name),
        ("Path", str(dist_location)),
        ("Error", error),
    )
    click.echo("Field  Value")
    click.echo("-----  -----")
    for field, value in rows:
        click.echo(f"{field:<14}{value}")
