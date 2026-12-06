# Add `click.echo_table()` for aligned plain-text tables

CLI tools constantly print small tables (`list`, `status`, `ps`). Today each one
reimplements column padding. Add a helper next to `click.echo`.

## Requirements

1. Add `click.echo_table(rows, headers=None, *, align=None, gap=2, separator="-",
   file=None, err=False, color=None)`, exported from `click`. It returns `None` and writes
   through `click.echo` (so `file`, `err` and `color` behave as they do there, including
   ANSI stripping when output is not a terminal).
2. `rows` is an iterable of iterables. Every cell is converted with `str()`, except that
   `None` becomes an empty string. Rows may have different lengths; short rows are padded
   with empty cells.
3. Each column is exactly as wide as its widest cell (including the header). Columns are
   joined with `gap` spaces. ANSI style sequences in cells (from `click.style`) do not count
   towards the width.
4. When `headers` is given, print the header line first, then a separator line made of the
   `separator` string repeated to each column's width (joined with the same gap), then the rows.
5. `align` is a string or sequence with one entry per column: `"l"` left (the default),
   `"r"` right, `"c"` centre. Missing entries mean `"l"`. With an odd amount of padding the
   extra space goes on the right of a centred cell. Any other entry raises `ValueError`.
6. Trailing whitespace is stripped from every printed line.
7. If there are no rows and no headers nothing is printed. If there are headers but no rows,
   only the header and separator lines are printed.
8. The output ends with a single newline (as `click.echo` does).

Existing behaviour must not change.
