# Group options into named sections in `--help`

Commands with many options produce one long, flat `Options:` list. Let authors group related
options under their own headings.

## Requirements

1. `click.Option` (and `@click.option`) accepts a new keyword `help_group: str | None = None`,
   stored on the option as `.help_group`. Default `None`.
2. In the command's `--help` output, options **without** a `help_group` are still listed under
   `Options:` (including the automatic `--help` option), exactly as before.
3. Options with a `help_group` are removed from `Options:` and listed in a separate section
   whose heading is the group name followed by a colon (for example `Network:`), formatted
   like the `Options:` section (same indentation and alignment style).
4. Sections for groups appear after `Options:`, in the order in which each group name first
   appears among the command's parameters. Within a section, options keep their declaration order.
5. Options with the same `help_group` string always end up in the same section, even if other
   options sit between them.
6. A `Group` (multi-command) shows its grouped sections after `Options:` and before `Commands:`.
7. Hidden options (`hidden=True`) stay hidden and never create a section on their own.
   If all options in a group are hidden the section is not printed.
8. A command with no `help_group` options produces byte-for-byte the same help as before.

Existing behaviour must not change.
