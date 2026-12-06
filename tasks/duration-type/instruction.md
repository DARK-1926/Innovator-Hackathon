# Add a `DURATION` parameter type to Click

Command-line tools constantly accept things like `--timeout 90s` or `--ttl 1h30m`.
Click has no built-in type for this. Add one.

## Requirements

1. Add a new parameter type exposed as `click.DURATION` (an instance, like `click.UUID`).
   Its `name` is `"duration"` and `repr()` is `"DURATION"`.
2. It converts text to a `datetime.timedelta`.
3. Accepted units (case-insensitive): `w` weeks, `d` days, `h` hours, `m` minutes, `s` seconds.
   Several components may be combined and ordered freely: `1h30m`, `2d4h`, `1w 2d`.
   Whitespace between components is ignored.
4. Components may be decimals: `1.5h` is ninety minutes.
5. A bare number with no unit means seconds: `90` is 90 seconds. A bare number is only
   allowed on its own, so `1h 30` is invalid.
6. An input that is empty, has an unknown unit (`5x`), or contains junk (`abc`, `h`) is
   rejected with the standard Click failure: `click.BadParameter` raised via `self.fail`,
   whose message contains `is not a valid duration`.
7. A `timedelta` passed in is returned unchanged.
8. It must work as an `@click.option(..., type=click.DURATION)`: a valid value reaches the
   command as a `timedelta`, an invalid one makes the command exit with code 2 and a
   usage error that mentions `is not a valid duration`.
9. `click.DURATION` is available as `click.types.DURATION` and `click.DURATION`.

Existing behaviour must not change.
