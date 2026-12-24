import logging
import sys
from importlib.metadata import version

import click

from entry_point_inspector.ep import ep
from entry_point_inspector.group import group


@click.group()
@click.version_option(
    version("entry_point_inspector"),
    prog_name="epi",
)
@click.option(
    "-v",
    "--verbose",
    count=True,
    help="Increase logging verbosity.",
)
@click.pass_context
def cli(ctx, verbose):
    """Tool for looking at the entry points on a system."""
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose
    if verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.WARNING)


cli.add_command(group)
cli.add_command(ep)


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    return cli.main(args=argv, prog_name="epi")


if __name__ == "__main__":
    sys.exit(main())
