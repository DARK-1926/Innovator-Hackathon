---
name: agent-architect
description: Use when designing an AI agent, multi-agent system, tool-using assistant, MCP-based product or agentic workflow for a hackathon; when choosing an agent framework (Claude Agent SDK, OpenAI Agents SDK, LangGraph, CrewAI, Google ADK); or when the user wants their agent project to stand out.
---

# Agent architect

Agent projects are the most saturated hackathon category in 2026. "A chatbot with tools" no longer
wins. What stands out: an agent that **does a real job end to end**, shows its work, is reliable in
the demo, and uses something newly possible.

## 1. Pick the framework for speed, not fashion
| Need | Pick |
|---|---|
| Fast prototype, Claude models, tools + subagents + sandboxing | Claude Agent SDK |
| Thin Python/TS agent with handoffs and guardrails, any OpenAI-compatible model | OpenAI Agents SDK |
| Durable, stateful flows, human approval steps, branching | LangGraph |
| Role-based "crew" demo by tomorrow | CrewAI |
| Google Cloud, Gemini, multimodal, A2A | Google ADK |
| Very simple single loop | No framework: a 60-line tool-calling loop is easier to debug |
Free-only budget: use free model tiers (Gemini API free tier for Flash models, OpenRouter free
models) or a local Ollama model for the product's own calls. Keep Claude Pro for building.
Check current free-tier limits on the provider's own page at the start of the event.

## 1b. Building blocks to reuse (2026, open source; verify versions with context7)
| Need | Use | Notes |
|---|---|---|
| Python agent with typed tools, structured output, MCP, evals | **Pydantic AI** (+ `pydantic_evals`) | The kit's `starters/agent-app` uses it; works with Gemini, OpenRouter, Ollama |
| TypeScript agent with workflows, RAG, evals | **Mastra** or the **Vercel AI SDK** | Mastra 1.0 (Jan 2026) bundles agents + workflows; AI SDK for Next.js UIs |
| Agent that browses websites | **browser-use** (Python, works with local Ollama) or **Stagehand** (TypeScript, caches actions) | Both MIT. Only automate sites whose terms allow it |
| Agent that writes and runs code safely | smolagents CodeAgent, or a sandbox (E2B / Docker) | Never run model-written code on the host unsandboxed |
| Long-term memory across sessions | **mem0** (simple), **Letta** (full stateful agent), **Graphiti/Zep** (facts that change over time) | Show the memory in the UI; it is the demo |
| Agent UI in the app | **AG-UI** (CopilotKit) for streaming agent state to React; **A2UI** (Google) for declarative generative UI; **MCP Apps** for UIs inside chat hosts | Generative UI is the 2026 "wow"; a tool result rendered as a live component |
| Voice agent (talk to it in the demo) | **Pipecat** (Python, BSD-2, simplest) or **LiveKit Agents** (WebRTC rooms, telephony) with Whisper/faster-whisper STT and **Kokoro** TTS locally, or hosted STT/TTS free tiers | Voice is a strong live wow; keep a text fallback, and test the mic setup in the venue |
| Local free model with tool calling | Ollama `gemma4:e2b` (tested: correct tool calls) via `http://localhost:11434/v1` | Good for offline demos; use a stronger cloud model for hard reasoning |

## 2. Architecture patterns that demo well
- **Plan, act, observe, with a visible trace**: stream each step to the UI (tool name, inputs,
  result). Judges trust what they can see.
- **Orchestrator + specialists**: one planner delegates to 2-3 narrow agents. More than that is
  rarely worth it in 24h.
- **Human-in-the-loop checkpoint**: the agent proposes, the user approves the risky step. This reads
  as "production-minded" to judges.
- **Memory that matters**: remember user preferences or past results across sessions, and show it.

## 3. Edges few teams use (verify current APIs with context7 before building)
- **MCP Apps** (shipped January 2026): an MCP tool can return a sandboxed **interactive UI** instead
  of text, rendered inside the host (e.g. Claude). A tool that returns a live chart, form or map
  inside the chat is a strong wow moment.
- **A2A protocol** (v1.0, Linux Foundation): MCP gives one agent its tools; A2A lets independent
  agents delegate to each other across services. A demo where your agent hires another team's
  agent via A2A is novel.
- **Agent payments (x402)**: agents paying per API call with stablecoin nanopayments; this won
  multiple tracks at ETHGlobal 2026 (see the web3 pack).
- **Self-improving context (ACE, ICLR 2026)**: the agent keeps an evolving playbook of lessons from
  its own traces using incremental updates (not full rewrites, which can collapse context).
  Show the playbook growing during the demo.
- **Ontology-grounded knowledge** (rag pack): the agent reasons over a knowledge graph with
  citations instead of a vector blob.
- **Local + cloud split**: private data handled by an on-device model, heavy reasoning in the cloud.

## 4. Reliability for the demo (most agent demos fail here)
- Deterministic demo mode: fixed seed data, temperature 0, and cached responses for slow or flaky
  external calls (clearly labelled in code).
- Timeouts and a visible fallback on every tool call.
- Cap loops (max steps) and show a graceful "I need help" state.
- Run the `agent-evals` skill: at least 10 golden test cases covering the demo path.

## 5. Open-source harnesses worth knowing
- **Hermes Agent** (Nous Research, MIT): persistent memory, skills, messaging gateway (Telegram,
  Discord, Slack), any model provider. Its strength is memory and packaging; one independent review
  found its "self-improvement" is mostly prompt templates. Good reference design or a base for a
  "personal agent" project; not a shortcut for coding.
- **DeepSeek's harness / DeepSeek V4 in Claude Code**: cheap per token, close to Sonnet-level for
  routine work in user reports; not free, so outside a free-only budget.
