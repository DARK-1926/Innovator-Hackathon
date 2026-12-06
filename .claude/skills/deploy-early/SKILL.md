---
name: deploy-early
description: Use at the end of the spec phase or start of the build phase, when the project first runs locally, when the user asks to deploy, host, share a link or "make it live", and before feature freeze and submission. Gets a live link in the first quarter of the event so deployment never fails at the end.
---

# Deploy early

Last-hour deploys fail: environment variables missing, build differs from dev, free tier sleeping.
Deploy a skeleton early, then redeploy at milestones.

## When
1. As soon as the app shows anything (end of SPEC or early BUILD): skeleton deploy.
2. After the hero feature works end to end.
3. Before feature freeze, and the final version before recording the demo video.

## How (JS / static front ends: Vite, Next.js, plain HTML)
Deploying publishes the app publicly. Ask the user before the first deploy of each project.
```bash
node .hackkit/bin.mjs deploy            # preview deployment
node .hackkit/bin.mjs deploy --prod     # production URL for judges
```
- The user logs in to Vercel once themselves (`npx vercel@65.17.0 login`). Never enter credentials
  for them. Without login, `--temporary` makes a temporary deployment they can claim later.
- Environment variables: add them in the Vercel dashboard (or `npx vercel@65.17.0 env add`), never in
  committed files. Only public, non-secret values may be exposed to the browser.
- The live URL is saved in `.hackkit/config.json` (`deploy.url`).
- Then check the live demo path:
  `node .hackkit/bin.mjs demo check --base-url <live url>`

## Python and other back ends
- Streamlit / Gradio demos: Hugging Face Spaces (free), push the repo to a new Space.
- FastAPI / Flask APIs: Render free web service (cold starts take up to a minute: warm it up before
  judging), or keep heavy ML local and show the recorded demo.
- Separate front end (Vercel) and API (Render/Spaces): set the API URL as an environment variable.

## AI apps
If the AI runs on a local model (Ollama), the live link cannot use it. In hour 1 pick a hosted provider
with a free tier (Gemini API key from AI Studio) behind an env var, with the local model as fallback and a
demo mode for judging.

## Before judging
Open the live link in a private window on a phone and a laptop. If anything depends on a local
model or a sleeping free tier, have the recorded backup video ready.
