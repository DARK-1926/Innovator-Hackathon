# Winning deck research: design rules for a 10-slide AI-eval deck

Status: PARTIAL. The target was 12-15 verified winning decks with design notes. Read-only web research only found about five usable sources. Most hackathon winner decks were either not publicly retrievable (Google Slides/PDF behind login or paywall, 403 responses) or did not carry a confirmed prize. Entries below are marked by how much they could be verified.

## Sources reviewed

| # | URL | What it is | Won / status | Slides | Verified? |
|---|-----|-----------|--------------|--------|-----------|
| 1 | https://www.ycombinator.com/blog/how-to-design-a-better-pitch-deck | Kevin Hale, YC design guidance for demo-day decks | Guidance, not a deck | n/a | Yes (fetched) |
| 2 | https://slidebean.com/blog/pitch-deck-case-study-airbnb (and launchrock mirror) | Airbnb original 2008 deck teardown | Famous seed pitch, not a hackathon | 14 | Partly (secondary article; slidebean returned 403, launchrock text used) |
| 3 | https://www.slideshare.net/ryangum/airbnb-pitch-deck-from-2008 | Copy of the Airbnb 2008 deck | Same as #2 | 14 | Yes (text titles only, no visuals) |
| 4 | https://docs.google.com/presentation/d/1zALewfH6YM6ic1kH9LsrB6kOL0sMsFsO/htmlpresent | SIH 2026 idea-submission template (blank) | Not a winning entry | 6 + 1 instruction slide | Yes (fetched; blank template) |
| 5 | https://github.com/varuntejreddy03/sih2025 | SIH 2025 PPT generator tool | Not a winning deck. Its "winner guidelines" are unsourced | 6 | Yes (fetched; 403 on direct repo view, summary from search cache) |
| 6 | https://devpost.com/software/smarteval | AI model-eval project, six-step flow with radar charts | No prize found | n/a | No (403) |
| 7 | https://devpost.com/software/modelmash-find-the-perfect-llm | LLM comparison project using multiple AI judges | No prize found | n/a | No (403) |
| 8 | https://www.linkedin.com / SIH 2025 PDF list: "Linear_Depression" (SIH25006, Ministry of Fisheries) | Listed as a software-edition first-prize team | Winner per college PDF | unknown | No deck found |
| 9 | https://stripe.com/en-gb-us/atlas/guides/pitchdeck and https://upmetrics.co/pitch-deck-examples/stripe | Stripe early pitch deck (2010 seed, circulated) | Famous, not a hackathon | ~10-14 (secondhand) | No (upmetrics 403; only search snippet) |
| 10 | https://devfolio.co/blog/the-discerning-machine/ | AI hackathon judging write-up | Not a deck | n/a | Search snippet only |

Not reached: Linear, Vercel, DoorDash (slidebean teardown), OpenAI/Google/AWS hackathon grand-prize decks, and any SIH grand-finale solution PPT. No confirmed winning-deck design observations exist for these in this run.

## Verified design observations

**YC / Kevin Hale guidance (source 1)**
- About 5-7 slides for a demo-day pitch, one idea per slide.
- Minimal text. Drop caveats and detail.
- Large, bold type in a simple face. No thin or faint gray text.
- Key text near the top, readable from the back of a room.
- State the takeaway in words (caption the graph), do not make viewers interpret it.
- Simple diagrams with few elements. Replace screenshots with simplified visuals or a short step list.
- Caption every photo. Avoid branding overload, animations, transitions, humor.

**Airbnb 2008 deck (sources 2-3)**
- 14 slides, story order: Cover, Problem, Solution, Market Validation, Market Size, Product, Business Model, Adoption Strategy, Competition, Competitive Advantages, Team, Press, User Testimonials, Financial.
- Problem and Solution each use three short statements (one keyword highlighted each).
- Evidence is shown as big numbers: 17K weekly Craigslist listings (SF + NY), 2B+ trips booked per year (sourced to Travel Industry Association), 10% commission, ~$200M revenue projection.
- Product slide is a three-step flow ("Search by City > Review Listings > Book it!") instead of a full screenshot.
- Competition is a 2x2 matrix (Offline/Online vs Affordable/Expensive).
- Most slides are a title plus one visual; press/testimonial slides carry the most text. Later redesign cut press quotes to three.
- Original used Helvetica. Palette and layout not verified from a source.

**SIH 2026 template (source 4)**
- Six content slides: Title, Idea, Technical Approach (flow chart/prototype), Feasibility & Risks, Impact, References. Submit as PDF.
- Bullet prompts only. Diagrams, infographics, pictures preferred to paragraphs.

**SIH 2025 generator repo (source 5)**
- Claims six slides, max six bullets per slide, architecture flowchart on the technical slide, about 30 seconds per slide. These are the author's rules, not verified from winning decks. Treat as weak evidence.

## 15 actionable design rules for a 10-slide AI-eval / benchmark task-generator deck

Rules marked [V] are backed by a verified source above. Rules marked [R] are reasoned recommendations, not sourced from a winning deck.

1. [V] One idea per slide. Ten slides should carry about five or six core claims, with the rest as support. Hale's 5-7 idea guidance applies.
2. [V] Put the takeaway in the title as a full sentence. Example: "Generated tasks catch regressions that our hand-written suite missed." Do not use topic-only titles.
3. [V] Large, bold type on the black header bar, white text. Avoid thin or gray body text. Key message sits at the top.
4. [R] Body text at most about 25 words per slide, three bullets max. Airbnb's pattern shows that a slide can work with a single number and a caption.
5. [V] Make evidence the big number: one large stat per evidence slide (tasks generated, pass-rate change, time saved), with a small source line beneath. Airbnb's 2B-trips and 17K-listings slides use this pattern.
6. [V] Replace screenshots with a simplified visual. If a UI image is needed, reduce it to a 3-step flow (for example "Describe > Generate > Score").
7. [V] Use one simple pipeline diagram with five or fewer nodes for the architecture slide (SIH template and Hale both favor a single flowchart). Do not draw a dense system diagram.
8. [V] Use a 2x2 or simple comparison table for "why this beats the alternative" (Airbnb competition 2x2). For example, manual task writing vs generated tasks, on cost and coverage.
9. [V] Caption every image, chart, or figure with a one-line takeaway. No unlabeled graphics.
10. [V] Story order to borrow: Problem, Solution, How it works, Evidence, Feasibility/risks, Impact, Team, Ask or next steps. Keep press/testimonial-style content to one slide at most.
11. [R] Footer gradient (blue to orange) is reserved for the template band only. Keep all content above it with clear margin. Put no body text on the gradient, and if white text is used there, check contrast.
12. [R] Use black and white for text and structure, with blue and orange as the only accent colors. Use orange for the one number or callout per slide, blue for diagrams. This keeps the palette consistent with the organiser template.
13. [V] No animations, transitions, logos beyond the organiser template, or decorative clip art (Hale).
14. [R] Keep one font family from the template. Use weight and size for hierarchy, not extra typefaces.
15. [R] If the organiser requires a PDF submission (as SIH does), export from the template and check the gradient footer and header render correctly in the PDF.

## Top 10 rules (summary)

1. One idea per slide; ten slides with five or six core claims.
2. Full-sentence takeaway titles on the black header bar.
3. Big, bold, high-contrast type; no thin gray text.
4. At most about 25 words of body text per slide.
5. One large number per evidence slide, with a source line.
6. Replace screenshots with a 3-step visual.
7. One pipeline diagram with five or fewer nodes.
8. Use a 2x2 comparison for the alternatives slide.
9. Caption every figure.
10. Keep the blue-to-orange footer free of content; use orange only as a single accent.

## Gaps and next steps

- No verified hackathon winner decks (SIH grand finale, Devpost/MLH/Google/AWS/OpenAI) were reached. To complete the set, fetch winners' Devpost "Winners" tabs directly, or the SIH 2025 winners' PDFs from the college portal, in a browser session.
- Linear, Vercel, and Stripe decks need a direct source (for example the Venture Capital Archive or Stripe's public guide PDF). The Venture Capital Archive page listed a Vercel deck dated 2020 but was not fetched.
