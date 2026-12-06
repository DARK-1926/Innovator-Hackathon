import click
from click.testing import CliRunner
from click.testing import Result


def _runner():
    return CliRunner()


def test_simple_prompt_recorded():
    @click.command()
    def cli():
        name = click.prompt("Name")
        click.echo(f"hi {name}")

    result = _runner().invoke(cli, input="Bob\n")
    assert result.exit_code == 0
    assert result.prompts == ["Name: "]


def test_default_in_prompt_text():
    @click.command()
    def cli():
        click.prompt("Port", default=8080)

    result = _runner().invoke(cli, input="\n")
    assert result.prompts == ["Port [8080]: "]


def test_confirm_recorded():
    @click.command()
    def cli():
        click.confirm("Go")

    result = _runner().invoke(cli, input="y\n")
    assert result.prompts == ["Go [y/N]: "]


def test_order_with_hidden_prompt():
    @click.command()
    def cli():
        click.prompt("User")
        click.prompt("Pw", hide_input=True)
        click.confirm("Sure", default=True)

    result = _runner().invoke(cli, input="bob\nsecret\ny\n")
    assert result.exit_code == 0
    assert result.prompts == ["User: ", "Pw: ", "Sure [Y/n]: "]


def test_no_prompts_gives_empty_list():
    @click.command()
    def cli():
        click.echo("hello")

    result = _runner().invoke(cli)
    assert result.prompts == []


def test_prompt_recorded_on_abort_when_input_exhausted():
    @click.command()
    def cli():
        click.prompt("Name")

    result = _runner().invoke(cli)
    assert result.exit_code == 1
    assert result.prompts == ["Name: "]


def test_each_invoke_has_its_own_list():
    @click.command()
    def ask():
        click.prompt("Name")

    @click.command()
    def quiet():
        click.echo("x")

    runner = _runner()
    first = runner.invoke(ask, input="a\n")
    second = runner.invoke(quiet)
    third = runner.invoke(ask, input="b\n")
    assert first.prompts == ["Name: "]
    assert second.prompts == []
    assert third.prompts == ["Name: "]
    assert first.prompts is not third.prompts


def test_mutating_result_prompts_does_not_leak():
    @click.command()
    def ask():
        click.prompt("Name")

    runner = _runner()
    first = runner.invoke(ask, input="a\n")
    first.prompts.append("junk")
    second = runner.invoke(ask, input="b\n")
    assert second.prompts == ["Name: "]


def test_has_prompt():
    @click.command()
    def cli():
        click.prompt("Your email")
        click.prompt("Your age", type=int)

    result = _runner().invoke(cli, input="a@b.c\n3\n")
    assert result.has_prompt("email")
    assert result.has_prompt("Your age")
    assert not result.has_prompt("password")


def test_has_prompt_empty():
    @click.command()
    def cli():
        pass

    result = _runner().invoke(cli)
    assert result.has_prompt("anything") is False


def test_result_constructor_prompts_argument():
    runner = _runner()
    base = dict(
        runner=runner,
        stdout_bytes=b"",
        stderr_bytes=b"",
        output_bytes=b"",
        return_value=None,
        exit_code=0,
        exception=None,
    )
    assert Result(**base).prompts == []
    assert Result(**base, prompts=None).prompts == []
    given = ["A: ", "B: "]
    res = Result(**base, prompts=given)
    assert res.prompts == ["A: ", "B: "]
    assert res.has_prompt("B")


def test_output_unchanged_by_recording():
    @click.command()
    def cli():
        name = click.prompt("Name")
        click.echo(f"hi {name}")

    result = _runner().invoke(cli, input="Bob\n")
    assert result.output == "Name: Bob\nhi Bob\n"
