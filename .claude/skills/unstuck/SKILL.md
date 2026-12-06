---
name: unstuck
description: Use after two failed attempts to fix the same bug, when an AI change broke something that used to work, when the same error keeps coming back, or when the user says "it's broken again". Breaks fix loops using checkpoints and evidence instead of guessing.
---

# Unstuck

Endless fix loops happen when the agent guesses repeatedly with a growing, confused context.
Stop guessing. Get evidence.

1. **Stop editing.** State the symptom in one sentence and the exact error text.
2. **Find the last good state.** `git log --oneline -15` shows auto-checkpoints. Identify the newest
   checkpoint where the feature worked (ask the user, or test checkpoints by checking out a file:
   `git show <sha>:<path>`).
3. **Diff, don't guess.** `git diff <good-sha> -- <paths>` shows exactly what changed since it
   worked. Most regressions are visible in this diff.
4. **Reproduce minimally.** Write the smallest command or test that shows the failure. Run it.
5. **One hypothesis at a time.** Write the hypothesis, the check that would confirm it, run the check.
   Only then change code.
6. **If the diff is a mess**, restore the files from the good checkpoint
   (`git restore --source=<good-sha> -- <paths>`) and re-apply only the intended change, smaller.
7. **Fresh context.** If this session has been going for a long time, write a 10-line summary of
   the problem and the evidence to `spec/bug-notes.md`, then continue in a new session (`/clear`).
8. **Library doubt?** Check the current API with context7 before assuming your code is wrong.
9. **Time-box.** If a non-demo-path bug costs more than 30 minutes, cut the feature (scope-guard).

Never use `git reset --hard`, `git clean -f` or force-push to escape; the guard hook blocks them.
