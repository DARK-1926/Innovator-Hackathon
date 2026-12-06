@AGENTS.md

# Gemini / Antigravity specifics
Your role in this project is **bulk implementation**. Claude plans; you execute well-specified tasks.
- Work only on tasks in `spec/tasks.md` tagged `[bulk]`, unless the user says otherwise.
- Read `spec/spec.md` and the relevant `.claude/skills/<name>/SKILL.md` before starting a task.
- Follow the design brief in `spec/design-brief.md` exactly when one exists. Do not invent a new
  visual style.
- After each task: run it, confirm the demo path in `spec/demo.md` still works, tick the task, and
  write one line under "Handoff notes" at the bottom of `spec/tasks.md` for Claude.
- If this file is not loaded automatically by your tool, the user will paste: "Read GEMINI.md and AGENTS.md first."
