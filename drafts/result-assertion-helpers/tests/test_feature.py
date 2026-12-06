import click
import pytest
from click.testing import CliRunner
from click.testing import Result


def make_cli(exit_code=0, lines=("alpha", "beta"), err=False):
    @click.command()
    def cli():
        for line in lines:
            click.echo(line, err=err)
        if exit_code:
            click.get_current_context().exit(exit_code)

    return cli


def run(**kwargs):
    return CliRunner().invoke(make_cli(**kwargs))


def test_output_lines_basic():
    assert run().output_lines == ["alpha", "beta"]


def test_output_lines_empty():
    assert run(lines=()).output_lines == []


def test_output_lines_includes_stderr():
    assert run(lines=("oops",), err=True).output_lines == ["oops"]


def test_assert_success_returns_self():
    result = run()
    assert result.assert_success() is result


def test_assert_success_failure_message():
    result = run(exit_code=3, lines=("boom",))
    with pytest.raises(AssertionError) as excinfo:
        result.assert_success()
    assert str(excinfo.value) == "expected exit code 0, got 3\nboom\n"


def test_assert_failure_any_nonzero():
    result = run(exit_code=2)
    assert result.assert_failure() is result


def test_assert_failure_on_success_raises():
    result = run(lines=("fine",))
    with pytest.raises(AssertionError) as excinfo:
        result.assert_failure()
    assert str(excinfo.value) == "expected a non-zero exit code, got 0\nfine\n"


def test_assert_failure_specific_code():
    result = run(exit_code=2)
    assert result.assert_failure(2) is result
    with pytest.raises(AssertionError) as excinfo:
        result.assert_failure(exit_code=5)
    assert str(excinfo.value) == "expected exit code 5, got 2\nalpha\nbeta\n"


def test_assert_failure_on_unhandled_exception():
    @click.command()
    def cli():
        raise ValueError("bad")

    result = CliRunner().invoke(cli)
    assert result.assert_failure(1) is result
    with pytest.raises(AssertionError):
        result.assert_success()


def test_assert_output_contains_pass():
    result = run()
    assert result.assert_output_contains("alpha", "beta") is result
    assert result.assert_output_contains() is result


def test_assert_output_contains_reports_first_missing():
    result = run()
    with pytest.raises(AssertionError) as excinfo:
        result.assert_output_contains("alpha", "zzz", "yyy")
    assert str(excinfo.value) == "output does not contain 'zzz'\nalpha\nbeta\n"


def test_chaining():
    result = run()
    chained = result.assert_success().assert_output_contains("alpha").assert_success()
    assert chained is result
    assert isinstance(chained, Result)
