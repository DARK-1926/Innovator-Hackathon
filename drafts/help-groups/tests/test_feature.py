import click
from click.testing import CliRunner


def help_of(cmd):
    return CliRunner().invoke(cmd, ["--help"]).output


def make():
    @click.command()
    @click.option("--name", help="Your name.")
    @click.option("--host", help_group="Network", help="Host.")
    @click.option("--user", help_group="Auth", help="User.")
    @click.option("--port", help_group="Network", help="Port.")
    def cli(name, host, user, port):
        pass

    return cli


def test_attribute():
    assert click.Option(["--a"]).help_group is None
    assert click.Option(["--a"], help_group="X").help_group == "X"


def test_sections_and_order():
    out = help_of(make())
    lines = out.splitlines()
    i_opts = lines.index("Options:")
    i_net = lines.index("Network:")
    i_auth = lines.index("Auth:")
    assert i_opts < i_net < i_auth
    options = lines[i_opts + 1 : i_net]
    assert any("--name" in line for line in options)
    assert any("--help" in line for line in options)
    assert not any("--host" in line or "--port" in line or "--user" in line for line in options)


def test_group_members_and_declaration_order():
    out = help_of(make())
    net = out.split("Network:")[1].split("Auth:")[0]
    assert net.index("--host") < net.index("--port")
    assert "--user" not in net
    auth = out.split("Auth:")[1]
    assert "--user" in auth and "--host" not in auth


def test_section_formatting_matches_options():
    out = help_of(make())
    lines = out.splitlines()
    net = lines[lines.index("Network:") + 1]
    assert net.startswith("  --host")
    assert net.rstrip().endswith("Host.")


def test_group_command_places_sections_before_commands():
    @click.group()
    @click.option("--debug", help_group="Dev", help="Debug.")
    def cli(debug):
        pass

    @cli.command()
    def sub():
        pass

    out = help_of(cli)
    assert out.index("Options:") < out.index("Dev:") < out.index("Commands:")


def test_hidden_options_do_not_create_sections():
    @click.command()
    @click.option("--secret", help_group="Hidden", hidden=True)
    @click.option("--open", help_group="Shown")
    def cli(secret, open):
        pass

    out = help_of(cli)
    assert "Hidden:" not in out and "--secret" not in out
    assert "Shown:" in out and "--open" in out


def test_no_groups_help_unchanged():
    @click.command()
    @click.option("--a", help="A.")
    def cli(a):
        pass

    assert help_of(cli) == (
        "Usage: cli [OPTIONS]\n\nOptions:\n  --a TEXT  A.\n  --help    Show this message and exit.\n"
    )
