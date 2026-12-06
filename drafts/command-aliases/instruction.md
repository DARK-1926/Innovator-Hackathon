# Add command aliases to `click.Group`

`git ci` and `git commit` run the same thing. Click groups cannot do that without a custom
`Group` subclass. Add first-class aliases.

## Requirements

1. `Group.add_command(cmd, name=None, aliases=None)` takes a new optional `aliases`
   argument: an iterable of extra names that run the same command.
2. `Group.command(...)` and `Group.group(...)` (and so `@cli.command(aliases=[...])`) accept an
   `aliases=` keyword and register it. `aliases` is **not** passed on to the `Command`
   constructor.
3. Invoking an alias runs the same command object as its main name, with the same arguments.
   The command works through both `CliRunner.invoke(cli, ["ci", ...])` and
   `group.get_command(ctx, "ci")`, which returns the very same object as for the main name.
4. A new attribute `Group.aliases` is a `dict` mapping each alias to the **main name** it
   points to (not to the alias of an alias). It is empty by default.
5. `Group.list_commands()` still returns only main names; aliases are not listed, and
   `Group.commands` only contains main names.
6. Registering an alias that is already a command name, already an alias, equal to its own
   command's name, or repeated in the same `aliases` list raises `ValueError`
   (message contains `already in use`). A failed `add_command` must leave the group unchanged
   (neither the command nor any of its aliases is registered).
7. In `--help`, a command with aliases is shown as `name (alias1, alias2)` in the order the
   aliases were registered. Commands without aliases are unchanged.
8. Aliases work for nested groups too, and an unknown name still produces the usual
   `No such command` error.

Existing behaviour must not change.
