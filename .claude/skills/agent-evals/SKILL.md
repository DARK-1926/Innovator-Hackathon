---
name: agent-evals
description: Use when an AI agent or LLM feature needs to be reliable for a demo, when outputs are inconsistent, when changing prompts or models, or when the user wants to prove quality to judges. Sets up golden test cases, regression tests (Promptfoo) and tracing (Langfuse), all free tiers.
---

# Agent evals

"It worked when I tried it" fails on stage. A small eval set makes the demo reliable and gives
judges evidence ("passes 18/20 golden cases").

## 1. Golden set first (30 minutes)
Write `evals/golden.yaml`: 10-20 realistic inputs, starting with every input used in
`spec/demo.md`, then edge cases (empty, ambiguous, adversarial, very long). For each, the
expected behaviour as checkable assertions, not exact strings.

## 2. Regression tests with Promptfoo (free, CLI)
`npx promptfoo@0.125.1 init` then edit `promptfooconfig.yaml`. Typical assertions:
`contains`, `icontains`, `is-json`, `javascript` (custom check), `llm-rubric` (model-graded; use a
cheap or free model as the grader). Run `npx promptfoo@0.125.1 eval` after every prompt or model
change; it is your safety net, like unit tests.
For a full agent (tools, multi-step), point Promptfoo at a small script/HTTP endpoint that runs the
agent and returns the final answer plus the tool trace.

## 3. Tracing with Langfuse (free cloud tier or self-hosted)
Instrument model and tool calls so you can see why a run failed. Useful in the demo too: a trace
view shows judges the agent's reasoning steps. Langfuse supports OpenTelemetry and most agent
frameworks; check its docs via context7 for the current SDK setup.

## 4. Deeper agent evals (optional)
Inspect AI (UK AI Security Institute, MIT licence) for multi-step agent tasks with sandboxes.

## 4b. Always run a baseline
Run the same eval against the plain version most teams would ship (same model, simple system prompt,
none of your guards). Report both numbers. If the baseline already scores well, say so and point to
where your design matters instead (Kyun practice run: plain prompt leaked 0-1/64 single-turn attacks;
the guard's value showed up mid-solve, so the README says that).

## 5. Report it
Put the pass rate and what the eval covers in the README ("evaluated on 20 golden cases incl.
adversarial inputs: 19/20 pass; the failure is X"). Honest numbers beat impressive ones.
