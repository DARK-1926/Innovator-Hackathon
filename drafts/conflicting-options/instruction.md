# Declare option relationships: `conflicts_with` and `requires`

Many CLIs have options that are mutually exclusive (`--json` vs `--yaml`) or that only make
sense together (`--output` needs `--format`). Today every app hand-rolls these checks in its
callback. Add declarative support to `click.Option`.

## Requirements

1. `click.Option` (and therefore `@click.option`) accepts two new keyword arguments:
   `conflicts_with` and `requires`. Each is a sequence of **parameter names** (the Python
   names, e.g. `"as_json"`, not `"--json"`). Both default to empty and are stored as tuples
   in attributes of the same name.
2. If an option with `conflicts_with=[...]` is given **on the command line** together with any
   of the listed parameters (also given on the command line), the command fails with
   `click.UsageError` (exit code 2) and the message
   `Option '--a' cannot be used together with '--b'.` using each option's usual error hint
   (`get_error_hint`).
3. If an option with `requires=[...]` is given on the command line but any listed parameter
   was not given on the command line, it fails with exit code 2 and the message
   `Option '--a' requires '--b'.`
4. Only values supplied on the **command line** count. A default, an environment variable or
   a prompt neither triggers a check nor satisfies a `requires`.
5. Unknown parameter names in either list are ignored for `conflicts_with` and are reported by
   their `repr` for `requires`: `Option '--a' requires 'nope'.`
6. Checks run for commands and for commands invoked through a group. They are skipped when
   `resilient_parsing` is on (shell completion must keep working).
7. An option that is not given on the command line never triggers its own rules.

Existing behaviour must not change.
