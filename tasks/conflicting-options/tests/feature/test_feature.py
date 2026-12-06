import click
from click.testing import CliRunner


def make():
    @click.command()
    @click.option("--json", "as_json", is_flag=True, conflicts_with=["as_yaml"])
    @click.option("--yaml", "as_yaml", is_flag=True)
    @click.option("--out", requires=["fmt"])
    @click.option("--fmt")
    @click.option("--mode", envvar="MODE_X", default="a", requires=["fmt"])
    def cli(as_json, as_yaml, out, fmt, mode):
        click.echo("ok")

    return cli


def test_attributes_stored_as_tuples():
    opt = click.Option(["--a"], conflicts_with=["b", "c"], requires=["d"])
    assert opt.conflicts_with == ("b", "c")
    assert opt.requires == ("d",)
    plain = click.Option(["--z"])
    assert plain.conflicts_with == () and plain.requires == ()


def test_conflict_detected():
    r = CliRunner().invoke(make(), ["--json", "--yaml"])
    assert r.exit_code == 2
    assert "Option '--json' cannot be used together with '--yaml'." in r.output


def test_conflict_detected_with_reversed_order():
    r = CliRunner().invoke(make(), ["--yaml", "--json"])
    assert r.exit_code == 2
    assert "cannot be used together with" in r.output


def test_single_option_allowed():
    for args in (["--json"], ["--yaml"], []):
        assert CliRunner().invoke(make(), args).exit_code == 0


def test_requires_missing():
    r = CliRunner().invoke(make(), ["--out", "x"])
    assert r.exit_code == 2
    assert "Option '--out' requires '--fmt'." in r.output


def test_requires_satisfied():
    r = CliRunner().invoke(make(), ["--out", "x", "--fmt", "j"])
    assert r.exit_code == 0 and r.output.strip() == "ok"


def test_default_and_envvar_do_not_trigger_or_satisfy():
    # --mode has a default and an envvar; neither may trigger "requires"
    assert CliRunner().invoke(make(), []).exit_code == 0
    r = CliRunner().invoke(make(), [], env={"MODE_X": "b"})
    assert r.exit_code == 0
    r = CliRunner().invoke(make(), ["--mode", "b"])
    assert r.exit_code == 2 and "Option '--mode' requires '--fmt'." in r.output


def test_envvar_does_not_satisfy_requires():
    @click.command()
    @click.option("--out", requires=["fmt"])
    @click.option("--fmt", envvar="FMT_X")
    def cli(out, fmt):
        pass

    r = CliRunner().invoke(cli, ["--out", "x"], env={"FMT_X": "j"})
    assert r.exit_code == 2


def test_unknown_names():
    @click.command()
    @click.option("--a", conflicts_with=["ghost"], requires=["nope"])
    def cli(a):
        pass

    r = CliRunner().invoke(cli, ["--a", "1"])
    assert r.exit_code == 2
    assert "Option '--a' requires 'nope'." in r.output

    @click.command()
    @click.option("--a", conflicts_with=["ghost"])
    def cli2(a):
        pass

    assert CliRunner().invoke(cli2, ["--a", "1"]).exit_code == 0


def test_inside_group_and_resilient_parsing():
    @click.group()
    def grp():
        pass

    grp.add_command(make(), "run")
    r = CliRunner().invoke(grp, ["run", "--json", "--yaml"])
    assert r.exit_code == 2
    cmd = make()
    with cmd.make_context("x", ["--json", "--yaml"], resilient_parsing=True) as ctx:
        assert ctx.params["as_json"] is True
