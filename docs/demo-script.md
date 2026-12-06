# Demo video script and shot list (about 3 minutes)

Record the screen with OBS or Win+G (Game Bar), 1080p, terminal font 18+, VS Code or Windows Terminal,
dark theme. Run each command once beforehand so Docker layers are cached and nothing waits on a pull.
Voice-over is yours; the lines below are suggestions. Cut dead time in post.

## Setup before you press record
```powershell
cd D:\innodata-hack
docker info | Select-String "Server Version"
$env:Path = "D:\tools\uv-bin;$env:Path"; harbor --version
```
Have open in tabs: the repo in VS Code, `tasks\duration-type\instruction.md`, `evidence\scorecard.md`.

## Shots
| # | Time | On screen | Say |
|---|---|---|---|
| 1 | 0:00-0:20 | Title slide, then the repo tree | "AI coding benchmarks need fresh, verified feature tasks. Writing them by hand does not scale, so we built SeamForge: a pipeline that reads a pinned repo and produces Harbor tasks that prove themselves." |
| 2 | 0:20-0:50 | Terminal: `python -m factory analyze` then open `evidence\seams.json` | "Stage 1 maps the extension seams of pallets/click at tag 8.5.1, commit cf19179, from its AST. Each seam family gives a different kind of feature, so tasks differ in behaviour, not wording." |
| 3 | 0:50-1:20 | VS Code: one task folder (`tasks\duration-type`): `instruction.md`, `task.toml` (base_commit), `solution\solution.patch`, `tests\fail_to_pass.json` | "Every package follows Harbor's layout. The instruction is the only thing a solver sees. base_commit is recorded in task.toml. fail_to_pass and pass_to_pass are computed by actually running the baseline and the reference in Docker." |
| 4 | 1:20-1:50 | Terminal: the two Harbor commands below, one after the other (cut the waiting) | "Harbor's nop check leaves the repo untouched and must score 0.0. Oracle applies the reference and must score 1.0." |
| 5 | 1:50-2:30 | Terminal: `python -m factory all`, speed up the wait; then show `evidence\scorecard.md` | "One command rebuilds all five tasks and runs the full gauntlet: nop and oracle through Harbor, regression guard, mutation testing on the reference patch, a cross-task matrix, an upstream-novelty check and an instruction-to-test alignment check." |
| 6 | 2:30-2:50 | Scorecard table close-up, then the cross-task matrix | "Every task scores nop 0, oracle 1. The matrix shows each task's solution fails the other tasks' tests, so the five tasks are really different." |
| 7 | 2:50-3:10 | Terminal: `python -m factory generate option-semantics` (only if a key is set; otherwise skip and say "plug in any model") | "Stage 2 is model-agnostic: Gemini or Claude drafts a new feature; failed validation is fed back for repair." |
| 8 | 3:10-3:20 | Closing slide | "Repeatable, validated, and honest about what it measured. Thanks." |

## Exact commands used in shots 4 and 5
```powershell
$env:Path = "D:\tools\uv-bin;$env:Path"
harbor run -p tasks\duration-type -a nop -k 1 -o evidence\demo-nop --no-delete -y
harbor run -p tasks\duration-type -a oracle -k 1 -o evidence\demo-oracle --no-delete -y
python -m factory all
```
Expected: nop mean 0.000, oracle mean 1.000. `python -m factory all` takes roughly 20-30 minutes
(Docker builds + 5 tasks x 2 Harbor runs + mutants + 20 matrix cells), so record shot 5 by starting it, then
pausing the recording and resuming when it prints the table (or run it once beforehand and replay the
last 30 lines with `Get-Content evidence\validate.log`).

## Tips
- Keep the terminal at 100x30; zoom the browser or editor so text is readable on a phone.
- Do not show your API key or environment variables.
- Upload as unlisted YouTube or Google Drive "anyone with the link", and paste that URL in the form.
