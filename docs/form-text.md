# Submission form text (character limits checked by script below)

## Prototype Brief (max 1024)
SeamForge is an automated Coding Task Factory for Harbor 0.25. It scans a pinned pallets/click checkout (8.5.1, full commit hash in task.toml), maps extension seams from the AST, and has an LLM draft NEW feature tasks (spec, reference patch, tests). It then renders a Harbor package and keeps it only if execution proves it: fail_to_pass and pass_to_pass are measured in Docker, nop scores 0.0, oracle 1.0, and 2434 existing click tests guard regressions. Each task is mutation-tested (deliberately broken reference code must fail the hidden tests), cross-checked so no task's solution passes another's tests, and grep-checked as absent from upstream. Seven distinct tasks (parameter type, option semantics, command aliases, table helper, help sections, and two generated autonomously for test utilities) are included with a generated scorecard. One command, python -m factory all, rebuilds and re-validates everything without an API key.

## Technology Stack (max 1024)
Harbor 0.25.0 (task format, nop and oracle validation), Docker (python:3.12-slim), pallets/click 8.5.1 as the target repo, pytest, git (patches generated with git diff), Python 3.12 standard library for the pipeline (analyze, generate, render, validate, mutation testing), Gemini API or the Claude CLI as swappable generator backends, Claude Sonnet 5.5 via Claude Code for the sample task drafts, Claude Haiku subagents for research, python-pptx and matplotlib for the deck, PowerPoint for PDF export.

## Fill-in fields
- Challenge: Coding Task Factory (Track 1)
- GitHub repo link: (public repo URL, you create it)
- Demo video link: (your recording)
- Deck: `deck/SeamForge_deck.pdf` (under 5 MB)
