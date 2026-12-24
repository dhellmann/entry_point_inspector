import logging
import sys
from types import SimpleNamespace

import pytest
from click.testing import CliRunner

from entry_point_inspector import app as app_module
from entry_point_inspector import ep as ep_module
from entry_point_inspector import group as group_module
from entry_point_inspector.app import cli, main


class FakeEntryPoint:
    def __init__(
        self,
        name,
        value,
        group_name="demo.group",
        dist=None,
        load_error=None,
    ):
        self.name = name
        self.value = value
        self.group = group_name
        self.dist = dist
        self.load_error = load_error

    def load(self):
        if self.load_error:
            raise self.load_error


def fake_dist(name, entry_points):
    return SimpleNamespace(
        metadata={"Name": name},
        entry_points=entry_points,
        _path=f"/packages/{name}",
    )


def test_root_help_lists_commands():
    result = CliRunner().invoke(cli, ["--help"])

    assert result.exit_code == 0
    assert "ep" in result.output
    assert "group" in result.output


def test_root_verbose_enables_debug_logging(monkeypatch):
    levels = []
    monkeypatch.setattr(
        app_module.logging,
        "basicConfig",
        lambda **kwargs: levels.append(kwargs["level"]),
    )

    result = CliRunner().invoke(cli, ["-v", "group", "list"])

    assert result.exit_code == 0
    assert levels == [logging.DEBUG]


def test_main_uses_provided_argv(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["--help"])

    assert exit_info.value.code == 0
    assert "Usage: epi" in capsys.readouterr().out


def test_main_uses_sys_argv_when_not_provided(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["epi", "--help"])

    with pytest.raises(SystemExit) as exit_info:
        main()

    assert exit_info.value.code == 0
    assert "Usage: epi" in capsys.readouterr().out


def test_group_list(monkeypatch):
    first = fake_dist(
        "first",
        [
            SimpleNamespace(group="alpha"),
            SimpleNamespace(group="beta"),
        ],
    )
    second = fake_dist("second", [SimpleNamespace(group="alpha")])
    monkeypatch.setattr(group_module, "distributions", lambda: [first, second])

    result = CliRunner().invoke(cli, ["group", "list"])

    assert result.exit_code == 0
    assert "alpha" in result.output
    assert "beta" in result.output
    assert result.output.index("alpha") < result.output.index("beta")


def test_group_list_without_entry_points(monkeypatch):
    monkeypatch.setattr(
        group_module,
        "distributions",
        lambda: [fake_dist("empty", [])],
    )

    result = CliRunner().invoke(cli, ["group", "list"])

    assert result.exit_code == 0
    assert "Name" in result.output


def test_group_show(monkeypatch):
    dist = fake_dist("demo", [])
    eps = [
        FakeEntryPoint("working", "demo.module:main", dist=dist),
        FakeEntryPoint(
            "broken",
            "demo.broken",
            dist=dist,
            load_error=RuntimeError("cannot load"),
        ),
    ]
    monkeypatch.setattr(
        group_module,
        "entry_points",
        lambda **kwargs: eps,
    )

    result = CliRunner().invoke(cli, ["group", "show", "demo.group"])

    assert result.exit_code == 0
    assert "working" in result.output
    assert "demo.module" in result.output
    assert "main" in result.output
    assert "broken" in result.output
    assert "cannot load" in result.output


def test_group_show_without_entry_points(monkeypatch):
    monkeypatch.setattr(group_module, "entry_points", lambda **kwargs: [])

    result = CliRunner().invoke(cli, ["group", "show", "empty.group"])

    assert result.exit_code == 0
    assert "Name" in result.output
    assert "Module" in result.output


def test_ep_show(monkeypatch):
    dist = fake_dist("demo", [])
    entry_point = FakeEntryPoint(
        "main",
        "demo.module:main",
        dist=dist,
    )
    monkeypatch.setattr(
        ep_module,
        "entry_points",
        lambda **kwargs: [entry_point],
    )

    result = CliRunner().invoke(
        cli,
        ["ep", "show", "demo.group", "main"],
    )

    assert result.exit_code == 0
    assert "Module" in result.output
    assert "demo.module" in result.output
    assert "Member" in result.output
    assert "main" in result.output
    assert "Distribution" in result.output
    assert "demo" in result.output


def test_ep_show_without_distribution_metadata(monkeypatch):
    entry_point = FakeEntryPoint("main", "baremodule")
    monkeypatch.setattr(
        ep_module,
        "entry_points",
        lambda **kwargs: [entry_point],
    )

    result = CliRunner().invoke(
        cli,
        ["ep", "show", "demo.group", "main"],
    )

    assert result.exit_code == 0
    assert "baremodule" in result.output
    assert "Distribution  unknown" in result.output
    assert "Path          unknown" in result.output


def test_ep_show_with_distribution(monkeypatch):
    dist = fake_dist("demo", [])
    entry_point = FakeEntryPoint(
        "main",
        "demo.module:main",
        group_name="demo.group",
        dist=dist,
    )
    dist.entry_points = [entry_point]
    monkeypatch.setattr(ep_module, "distributions", lambda: [dist])

    result = CliRunner().invoke(
        cli,
        [
            "ep",
            "show",
            "demo.group",
            "main",
            "--distribution",
            "demo==1.0",
        ],
    )

    assert result.exit_code == 0
    assert "demo.module" in result.output
    assert "main" in result.output


def test_ep_show_missing_entry_point(monkeypatch):
    monkeypatch.setattr(ep_module, "entry_points", lambda **kwargs: [])

    result = CliRunner().invoke(
        cli,
        ["ep", "show", "missing.group", "missing"],
    )

    assert result.exit_code != 0
    assert "Could not find 'missing'" in result.output
    assert "missing.group" in result.output


def test_ep_show_missing_distribution(monkeypatch):
    monkeypatch.setattr(ep_module, "distributions", list)

    result = CliRunner().invoke(
        cli,
        [
            "ep",
            "show",
            "demo.group",
            "main",
            "--distribution",
            "demo==1.0",
        ],
    )

    assert result.exit_code != 0
    assert "Could not find 'main'" in result.output
    assert "demo==1.0" in result.output


def test_ep_show_reports_load_error(monkeypatch):
    dist = fake_dist("demo", [])
    entry_point = FakeEntryPoint(
        "broken",
        "demo.broken",
        dist=dist,
        load_error=ImportError("plugin failed"),
    )
    monkeypatch.setattr(
        ep_module,
        "entry_points",
        lambda **kwargs: [entry_point],
    )

    result = CliRunner().invoke(
        cli,
        ["ep", "show", "demo.group", "broken"],
    )

    assert result.exit_code == 0
    assert "ImportError" in result.output
    assert "plugin failed" in result.output
