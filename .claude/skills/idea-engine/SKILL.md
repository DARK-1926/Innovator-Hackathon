---
name: idea-engine
description: Use at the start of a hackathon, or whenever the user asks for project ideas, wants to pick or validate an idea, or pastes an event page, tracks, sponsors or rules. Produces novelty-scored ideas mapped to the judging rubric instead of generic AI brainstorm output.
---

# Idea engine

Why this exists: plain "give me hackathon ideas" prompts return the same ideas for every team
(AI study buddy, AI health coach, resume reviewer). Teams that reliably place top-20 but never win
usually lose on **idea novelty and problem depth**, not code. Recent Claude hackathon winners were a
lawyer, a cardiologist, a road-infrastructure specialist and a musician: people with a real problem
from a real domain.

## Fixed problem or design challenge? Short path
If the organisers fixed the problem (a landing page for X, a given dataset, a set brief), skip idea
generation and scoring. Do Step 1 (recon: rules, rubric with weights, deliverables, provided assets),
add a saturation list (what every team will build from this brief), choose the twist or medium that
beats it, then go to `spec-first`. Design-heavy rubrics go straight to the design research stage.

## Step 1: Recon (delegate the web work to the `scout` agent)
Collect into `spec/recon.md`:
1. **Rules**: team size, what code may pre-exist, required tech, submission format (video length,
   repo, deployed link), deadlines in local time.
2. **Judging criteria and weights** verbatim. If not published, assume: impact 25, technical
   execution 25, innovation 25, presentation/UX 25.
3. **Tracks and sponsor prizes**: what each sponsor's API/product is, and what a sponsor judge
   would love to see built with it. Sponsor prizes are often less contested than the grand prize.
4. **Past winners** of this event or its closest equivalents (Devpost project galleries, ETHGlobal
   showcase, Kaggle write-ups, event blog posts). Note what won and *why*: the pattern, not the idea.
5. **Saturation list**: ideas that are clearly overdone for this theme. These are banned unless the
   twist is strong.

## Step 2: Generate from problems, not from technology
Generate 12 candidate ideas using at least four of these lenses (label each idea with its lens):
- **Domain insider**: a painful workflow in a field the user knows or can quickly learn
  (their college, family business, city, a hobby). Ask the user one question about their own world.
- **Newly possible**: something that only became buildable in the last 6 months (MCP Apps
  interactive UIs, cheap reasoning models, on-device 4B models, tabular foundation models,
  agent payments, real-time voice). Judges explicitly reward "couldn't have built this last year".
- **Sponsor-native**: the most creative possible use of a sponsor's API, not the tutorial use.
- **Invert the obvious**: take the saturated idea and flip the user, the medium or the incentive.
- **Local context**: India-specific constraints (UPI, regional languages, low bandwidth, Bharat
  scale, government data portals) that global teams will not think of.
- **Research-to-product**: a 2025-2026 paper technique turned into a usable tool (see the rag, ml,
  agentic packs for candidates such as ontology-guided GraphRAG or self-improving context).

## Step 3: Score honestly (write to `spec/ideas.md` using `.hackkit/templates/idea-scorecard.md`)
Score 1-5 each:
| Criterion | Question |
|---|---|
| Novelty | Would a judge have seen this 3 times today? (5 = never) |
| Pain | Can you name a specific person who has this problem weekly? |
| Demo-ability | Can the value be shown in 90 seconds with one "wow" moment? |
| Feasibility | Can ONE beginner-plus-AI build the hero feature in 40% of the event time? |
| Rubric fit | Map to each weighted judging criterion |
| Sponsor fit | Does it naturally use a sponsor's product for a prize? |
Weighted total = rubric weights applied. Reject anything with Feasibility < 3 or Novelty < 3.

## Step 4: Pressure-test the top 3
For each: the one-sentence pitch, the hero feature, the 90-second wow moment, the biggest technical
risk and how to de-risk it in the first 2 hours, and "why hasn't this been built?" (if the honest
answer is "it has", search for it and check).

Then the **10-star pass** (from gstack's CEO review): describe the 10-star version of the winner
(what would make a judge say "I want this today"), then cut it back to what fits the hours. The cut
version keeps the one thing that made the 10-star version special.

## Step 5: Decide
Recommend one idea with reasons. The user decides. Record the decision at the top of `spec/ideas.md`
and move to the `spec-first` skill.
