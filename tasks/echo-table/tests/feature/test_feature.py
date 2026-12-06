import io

import pytest

import click


def render(*args, **kwargs):
    buf = io.StringIO()
    click.echo_table(*args, file=buf, **kwargs)
    return buf.getvalue()


def test_basic_with_headers():
    out = render([["a", 1], ["bbb", 22]], headers=["name", "n"])
    assert out == "name  n\n----  --\na     1\nbbb   22\n"


def test_no_headers_left_aligned():
    assert render([["x", "yy"], ["zzz", "q"]]) == "x    yy\nzzz  q\n"


def test_none_and_short_rows():
    out = render([["a", None, "c"], ["b"]], headers=["h1", "h2", "h3"])
    assert out == "h1  h2  h3\n--  --  --\na       c\nb\n"


def test_align_right_and_center():
    out = render([["x", "1"], ["yyyy", "22"]], headers=["name", "num"], align="rr")
    assert out == "name  num\n----  ---\n   x    1\nyyyy   22\n"
    out = render([["ab", "x"]], headers=["abcde", "xyz"], align=["c", "c"])
    assert out == "abcde  xyz\n-----  ---\n ab     x\n"


def test_centre_extra_space_goes_right():
    out = render([["a"]], headers=["abcd"], align="c")
    assert out == "abcd\n----\n a\n"


def test_missing_align_entries_default_left():
    out = render([["a", "b"]], headers=["aaa", "bbb"], align="r")
    assert out == "aaa  bbb\n---  ---\n  a  b\n"


def test_invalid_align():
    with pytest.raises(ValueError):
        render([["a"]], align="x")


def test_gap_and_separator():
    out = render([["a", "b"]], headers=["h1", "h2"], gap=4, separator="=")
    assert out == "h1    h2\n==    ==\na     b\n"


def test_empty_cases():
    assert render([]) == ""
    assert render([], headers=["ab", "c"]) == "ab  c\n--  -\n"


def test_ansi_width_ignored_and_stripped():
    styled = click.style("ab", fg="red")
    out = render([[styled, "1"], ["abcd", "2"]], headers=["k", "v"], color=False)
    assert out == "k     v\n----  -\nab    1\nabcd  2\n"


def test_ansi_kept_when_color_forced():
    styled = click.style("ab", fg="red")
    out = render([[styled, "1"], ["abcd", "2"]], color=True)
    assert out.splitlines()[0] == styled + "    1"


def test_iterables_and_non_strings():
    out = render(iter([iter([1, 2.5]), (True, None)]), headers=("a", "b"))
    assert out == "a     b\n----  ---\n1     2.5\nTrue\n"


def test_err_flag(capsys):
    click.echo_table([["a", "b"]], err=True)
    captured = capsys.readouterr()
    assert captured.out == "" and captured.err == "a  b\n"


def test_default_goes_to_stdout(capsys):
    click.echo_table([["a", "b"]])
    captured = capsys.readouterr()
    assert captured.out == "a  b\n" and captured.err == ""
