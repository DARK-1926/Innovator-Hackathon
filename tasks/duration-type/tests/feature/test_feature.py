from datetime import timedelta

import pytest

import click
from click.testing import CliRunner


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("90", timedelta(seconds=90)),
        ("90s", timedelta(seconds=90)),
        ("5m", timedelta(minutes=5)),
        ("1h30m", timedelta(hours=1, minutes=30)),
        ("2d4h", timedelta(days=2, hours=4)),
        ("1w 2d", timedelta(weeks=1, days=2)),
        ("1.5h", timedelta(minutes=90)),
        ("30m1h", timedelta(hours=1, minutes=30)),
        ("1H 30M", timedelta(hours=1, minutes=30)),
        ("0s", timedelta(0)),
    ],
)
def test_duration_converts(text, expected):
    assert click.DURATION.convert(text, None, None) == expected


@pytest.mark.parametrize("text", ["", "abc", "5x", "h", "1h 30", "1h30", "--1h", "1h!"])
def test_duration_rejects(text):
    with pytest.raises(click.BadParameter, match="is not a valid duration"):
        click.DURATION.convert(text, None, None)


def test_duration_passthrough_and_identity():
    td = timedelta(hours=2)
    assert click.DURATION.convert(td, None, None) is td
    assert click.types.DURATION is click.DURATION
    assert click.DURATION.name == "duration"
    assert repr(click.DURATION) == "DURATION"


def test_duration_in_option():
    @click.command()
    @click.option("--ttl", type=click.DURATION)
    def cli(ttl):
        click.echo(f"{type(ttl).__name__}:{ttl.total_seconds():g}")

    runner = CliRunner()
    ok = runner.invoke(cli, ["--ttl", "1h30m"])
    assert ok.exit_code == 0
    assert ok.output.strip() == "timedelta:5400"
    bad = runner.invoke(cli, ["--ttl", "soon"])
    assert bad.exit_code == 2
    assert "is not a valid duration" in bad.output
