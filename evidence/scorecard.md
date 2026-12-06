# Validation scorecard (click 8.5.1 @ `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`)

| task | family | f2p | p2p | nop | oracle | mutants killed | upstream-absent | aligned |
|---|---|---|---|---|---|---|---|---|
| click-result-prompts | testing-utility | 11 | 2434 | 0.0 | 1.0 | 9/9 (100%) | yes | yes |
| command-aliases | command-routing | 10 | 2434 | 0.0 | 1.0 | 18/18 (100%) | yes | yes |
| conflicting-options | option-semantics | 10 | 2434 | 0.0 | 1.0 | 11/11 (100%) | yes | yes |
| duration-type | param-type | 20 | 2434 | 0.0 | 1.0 | 24/26 (92%) | yes | yes |
| echo-table | output-helper | 14 | 2434 | 0.0 | 1.0 | 29/29 (100%) | yes | yes |
| help-groups | help-formatting | 6 | 2434 | 0.0 | 1.0 | 5/5 (100%) | yes | yes |
| result-assertion-helpers | testing-utility | 12 | 2434 | 0.0 | 1.0 | 14/14 (100%) | yes | yes |

## Cross-task matrix

Rows apply task A's reference patch; cells count how many of task B's feature tests then pass (0 = tasks are genuinely different).

| patch \ tests | click-result-prompts | command-aliases | conflicting-options | duration-type | echo-table | help-groups | result-assertion-helpers |
|---|---|---|---|---|---|---|---|
| click-result-prompts | - | 0 | 0 | 0 | 0 | 0 | 0 |
| command-aliases | 0 | - | 0 | 0 | 0 | 0 | 0 |
| conflicting-options | 0 | 0 | - | 0 | 0 | 0 | 0 |
| duration-type | 0 | 0 | 0 | - | 0 | 0 | 0 |
| echo-table | 0 | 0 | 0 | 0 | - | 0 | 0 |
| help-groups | 0 | 0 | 0 | 0 | 0 | - | 0 |
| result-assertion-helpers | 0 | 0 | 0 | 0 | 0 | 0 | - |

## Surviving mutants (review for equivalence)

- `duration-type` src/click/types.py:940 const+1: `seconds += float(number) * self._UNITS.get(unit or "s", 1)` -> `seconds += float(number) * self._UNITS.get(unit or "s", 2)`
- `duration-type` src/click/types.py:942 const+1: `count += 1` -> `count += 2`
