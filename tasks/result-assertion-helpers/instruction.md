# Assertion helpers on `click.testing.Result`

## Motivation

Tests written with `CliRunner` repeat the same boilerplate: `assert result.exit_code == 0, result.output`, and splitting `result.output` into lines. Failure messages are often missing the command output, which makes debugging hard. `Result` should provide small helpers that check the outcome and put the captured output in the failure message.

## Requirements

Add the following to `click.testing.Result`:

1. A read-only property `output_lines` returning `list[str]`. It equals `self.output.splitlines()`, so it uses the mixed stdout and stderr output as the user would see it. Empty output gives `[]`, and a trailing newline does not add an empty last item.

2. A method `assert_success(self) -> Result`. If `self.exit_code == 0`, it returns `self`. Otherwise it raises `AssertionError` with the message `f"expected exit code 0, got {self.exit_code}\n{self.output}"`.

3. A method `assert_failure(self, exit_code: int | None = None) -> Result`.
   - With `exit_code=None` (the default), it returns `self` when `self.exit_code != 0`. When `self.exit_code == 0` it raises `AssertionError` with the message `f"expected a non-zero exit code, got 0\n{self.output}"`.
   - With an integer `exit_code`, it returns `self` when `self.exit_code == exit_code`. Otherwise it raises `AssertionError` with the message `f"expected exit code {exit_code}, got {self.exit_code}\n{self.output}"`.

4. A method `assert_output_contains(self, *fragments: str) -> Result`.
   - For each fragment, in the order given, check that the fragment is a substring of `self.output`.
   - At the first fragment that is missing, raise `AssertionError` with the message `f"output does not contain {fragment!r}\n{self.output}"`.
   - If all fragments are present, or no fragments are given, return `self`.

5. All three assertion methods return the same `Result` instance on success, so calls can be chained, for example `result.assert_success().assert_output_contains("a", "b")`.

6. Commands that raise an unhandled exception (caught by the runner, `exit_code == 1`) are treated like any other result with exit code 1.

Existing behaviour must not change.
