import pytest

import click
from click.testing import CliRunner


def make_group():
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["ci", "c"])
    @click.argument("msg")
    def commit(msg):
        click.echo(f"committed {msg}")

    @cli.command()
    def status():
        click.echo("clean")

    return cli


def test_alias_runs_same_command():
    cli = make_group()
    for name in ("commit", "ci", "c"):
        r = CliRunner().invoke(cli, [name, "hi"])
        assert r.exit_code == 0 and r.output == "committed hi\n"


def test_get_command_returns_same_object():
    cli = make_group()
    ctx = click.Context(cli)
    assert cli.get_command(ctx, "ci") is cli.get_command(ctx, "commit")
    assert cli.get_command(ctx, "nope") is None


def test_aliases_attribute_and_listing():
    cli = make_group()
    assert cli.aliases == {"ci": "commit", "c": "commit"}
    ctx = click.Context(cli)
    assert cli.list_commands(ctx) == ["commit", "status"]
    assert set(cli.commands) == {"commit", "status"}
    assert click.Group().aliases == {}


def test_help_shows_aliases_in_order():
    r = CliRunner().invoke(make_group(), ["--help"])
    assert "commit (ci, c)" in r.output
    assert "  status" in r.output and "status (" not in r.output


def test_add_command_aliases_argument():
    cli = click.Group("g")

    @click.command()
    def run():
        click.echo("ran")

    cli.add_command(run, "go", aliases=("g1", "g2"))
    assert cli.aliases == {"g1": "go", "g2": "go"}
    assert CliRunner().invoke(cli, ["g2"]).output == "ran\n"


def test_group_decorator_aliases_and_nesting():
    @click.group()
    def cli():
        pass

    @cli.group(aliases=["rm"])
    def remote():
        pass

    @remote.command(aliases=["a"])
    def add():
        click.echo("added")

    r = CliRunner().invoke(cli, ["rm", "a"])
    assert r.exit_code == 0 and r.output == "added\n"
    assert cli.aliases == {"rm": "remote"}


def test_conflicts_raise_and_leave_group_unchanged():
    cli = make_group()

    @click.command()
    def other():
        pass

    for bad in (["status"], ["ci"], ["other"], ["x", "x"]):
        with pytest.raises(ValueError, match="already in use"):
            cli.add_command(other, aliases=bad)
        assert "other" not in cli.commands
        assert "x" not in cli.aliases
    assert cli.aliases == {"ci": "commit", "c": "commit"}


def test_alias_equal_to_own_name_rejected():
    cli = click.Group("g")

    @click.command()
    def run():
        pass

    with pytest.raises(ValueError, match="already in use"):
        cli.add_command(run, aliases=["run"])
    assert "run" not in cli.commands


def test_unknown_command_still_errors():
    r = CliRunner().invoke(make_group(), ["zzz"])
    assert r.exit_code == 2 and "No such command" in r.output


def test_commands_without_aliases_unchanged():
    cli = click.Group("g")

    @cli.command()
    def plain():
        pass

    assert cli.aliases == {}
    assert "plain" in CliRunner().invoke(cli, ["--help"]).output
