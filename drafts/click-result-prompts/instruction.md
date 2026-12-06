# Record prompts shown during `CliRunner.invoke`

## Motivation

When testing interactive commands, `Result.output` mixes prompt text with echoed input and other output, so tests cannot easily check which questions a command asked, or in what order. Add first-class prompt recording to the testing utilities.

## Requirements

1. `click.testing.Result` gains a public attribute `prompts: list[str]`. It holds, in order, every prompt string that the command passed to Click's prompt machinery (`click.prompt`, `click.confirm`, and prompts with `hide_input=True`) during that invocation.
2. Each entry is exactly the string that Click hands to the underlying input function, i.e. the fully built prompt text including suffix, default and choices markers. For example `click.prompt("Name")` records `"Name: "`, `click.prompt("Port", default=8080)` records `"Port [8080]: "`, and `click.confirm("Go")` records `"Go [y/N]: "`.
3. Hidden-input prompts (`click.prompt("Pw", hide_input=True)`) are recorded in the same list, in call order alongside visible prompts.
4. A prompt is recorded when it is shown, before input is read. If the input is exhausted and the command aborts, the prompt that triggered the abort is still present in `Result.prompts`.
5. A command that never prompts yields `Result.prompts == []`.
6. Each call to `CliRunner.invoke` produces its own list. Prompts from an earlier invocation never appear in a later result, and mutating one result's `prompts` list must not affect any other result or the runner.
7. `Result.__init__` accepts an optional keyword argument `prompts: list[str] | None = None`. When omitted or `None`, `Result.prompts` is an empty list.
8. `Result.has_prompt(text: str) -> bool` returns `True` if `text` is a substring of at least one recorded prompt, otherwise `False`. An empty `prompts` list always gives `False`.
9. The existing contents of `output`, `stdout`, `stderr`, `exit_code` and so on are unchanged by this feature.

Existing behaviour must not change.
