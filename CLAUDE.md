@AGENTS.md

# Claude Code specifics
- Subagents in `.claude/agents/`: `scout` (research on Haiku), `qa` (verify the demo path), `judge`
  (harsh pre-submission review), plus pack agents such as `design-critic`. Delegate to them instead of
  doing long searches or test runs in the main context.
- Use plan mode for any change that touches more than 3 files or the data model.
- Start a fresh session (`/clear`) between unrelated tasks; `spec/` files carry the context, so you
  never need a long chat history.
- Hooks are active: a guard blocks destructive shell commands, every turn is auto-committed, and the
  event clock line at the top of each prompt tells you the current phase. Respect the phase.
- MCP: `context7` for current library docs (all packs); `playwright` for browser checks (web pack).
  The desktop app's built-in browser also works for visual checks.
