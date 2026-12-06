# Deck / slide skill research (Claude Code agent skills)

Research date: 2026-12-06. Read-only: no repos were cloned and no downloaded code was run. Stars and dates come from the GitHub REST API via WebFetch (cached up to 15 min). Where the API was unavailable, the figure is marked.

## Summary table

| # | Skill / repo | Path | Stars | License | Last push | Engine |
|---|---|---|---|---|---|---|
| 1 | anthropics/skills | skills/pptx | 204,910 (repo-wide) | LICENSE.txt present, repo API reports null SPDX. Skill folder LICENSE.txt is Proprietary per third-party listings; not fully verified | 2026-12-04 | PptxGenJS (JS) + python for inspection |
| 2 | proyecto26/slides-ai-plugin | skills/pptx-slides | 48 | MIT | 2026-04-13 | PptxGenJS via Bun |
| 3 | fcakyon/claude-codex-settings | plugins/openai-office-skills/skills/slides (mirror) | 1,225 (repo-wide, multi-plugin) | Apache-2.0 | 2026-12-05 | PptxGenJS |
| 4 | davila7/claude-code-templates | pptx skill (path not confirmed on page) | 34,835 (repo-wide, 900+ skills) | MIT | 2026-12-06 | unknown |
| 5 | zl190/md-slides | .claude/skills/md-slides | 9 | none listed | 2026-02-05 | Markdown to Marp/Pandoc to PDF/PPTX/HTML |
| 6 | Marp-based skills (omerr/claude-skills create-marp-deck, mathews-tom/armory marp-slides) | various | not checked (directory listings only) | not checked | not checked | Marp CLI |

Notes: openai/skills (29,341 stars, updated 2026-12-06, license null) does NOT contain a `slides` folder under `skills/.curated`. The OpenAI slides skill was only found via the fcakyon mirror, so treat its upstream location as unverified. Star counts from third-party directories (skills.sh, claudeskills.info) were inconsistent and are not used here.

## Per-skill detail

### 1. anthropics/skills, skills/pptx
- URL: https://github.com/anthropics/skills/tree/main/skills/pptx
- Stars: 204,910 (repo-wide, not pptx-specific). Last push 2026-12-04.
- Licence: the repo API returns no SPDX id. The folder includes LICENSE.txt. Directory aggregators call it "proprietary"; read that file before reuse. Treat as NOT freely reusable until checked.
- SKILL.md (read via raw.githubusercontent): create = write a PptxGenJS script with theme/layouts/placeholders; edit = unpack XML, edit slides, re-zip; read = text/notes extraction or thumbnail grid. PptxGenJS gotchas (10in x 5.625in default, hex colors without #, fresh option objects, bullet:true, no gradient fills).
- Speaker notes: `slide.addNotes()`, plain text, once per slide.
- Size guidance: titles 36-44pt, body 14-16pt, captions 10-12pt, margins 0.5in minimum. No explicit per-slide word limit.
- Render-to-image QA loop: slide_text.py, validate.py, soffice.py to PDF, pdftoppm to JPEG, visually inspect, fix, and regenerate everything.
- Scripts (all described as local): slide_text.py, thumbnail.py, add_slide.py, clean.py, apply_theme.js, office/validate.py, office/soffice.py. No network calls described. Only conditional fallbacks: `npm install pptxgenjs` and `npm install react-icons react react-dom sharp` if require fails.
- Safety: no postinstall hooks or curl|sh in SKILL.md. Scripts themselves were not reviewed line by line (the fetch tool returned no file bodies), so this is a partial vet.

### 2. proyecto26/slides-ai-plugin, skills/pptx-slides
- URL: https://github.com/proyecto26/slides-ai-plugin
- Stars: 48. License: MIT. Last push 2026-04-13 (5 commits total).
- SKILL.md could not be fetched (raw path returned 404, so the layout may differ); description taken from the README.
- Workflow: slide-design orchestrator (content discovery, structure, style, format) then pptx-slides. validateDeck() runs before every save.
- Validation: per-slide bbox overlap, slide bounds, font minimum 14pt, max 6 bullets, speaker notes required on every content slide. A Stop hook enforces the notes check.
- Size/density limits (explicit): 10x5.625in, body 18pt preferred / 14pt floor, max 6 bullets, code slides max 15 lines, feature grids max 6 cards, timelines max 5 milestones, metrics 3-4.
- Safety flags: hooks/hooks.json (PostToolUse and Stop) not inspected. Dependencies auto-install on first run via `npx -y bun` (pulls skia-canvas, fontkit, linebreak, prismjs). Install via `npx skills add`, plugin marketplace, or git clone. No curl|sh seen. Review hooks and first-run install path before use.

### 3. fcakyon/claude-codex-settings (mirror of openai slides and anthropic pptx skills)
- URL: https://github.com/fcakyon/claude-codex-settings
- Stars: 1,225 (repo-wide, multi-plugin). License: Apache-2.0. Last push 2026-12-05.
- openai-office-skills/skills/slides SKILL.md (read via raw): workflow = choose new/recreate/edit, set 16:9, copy bundled helper folder, build in JS, render to PNGs (render_slides.py), contact sheet (create_montage.py), review, fix, run slides_test.py overflow check, deliver .pptx plus .js source.
- Strong points: explicit render-to-PNG loop; native charts preferred; text sizing via autoFontSize/calcTextBox instead of PptxGenJS fit options; latexToSvgDataUri and codeToRuns helpers; detect_font.py to catch substituted fonts.
- Gaps: no explicit density limits or speaker-notes rule.
- Anthropic-office mirror pptx SKILL.md: same structure as upstream. Notes "pptxgenjs preinstalled, don't npm install first". Lists pip deps (markitdown[pptx], Pillow, defusedxml, lxml) without install commands. Requires LibreOffice and Poppler, not installed by the doc.
- Safety: plugin hooks (guard.py, humanize.py, precompact_priorities.sh, session_start_chat_id.py) run on tool events; code not inspected. Some plugins make network calls to external model services (codex-advisor sends conversation to a third-party model). Not relevant to deck skills but a reason to install only the slides/pptx plugin, not the whole repo.

### 4. davila7/claude-code-templates
- URL: https://github.com/davila7/claude-code-templates
- Stars: 34,835 (repo-wide). License: MIT. Last push 2026-12-06.
- The pptx skill's path and SKILL.md were not confirmed (page did not show it). Aggregators list a pptx skill here; not vetted in depth.
- Safety: the documented install is `npx claude-code-templates@latest`, which runs whatever is on npm at execution time (not pinned). Its `--chats` dashboard exposes conversation history on localhost:9876. Its README claims a SkillSpector scan of PRs, which was not verified.

### 5. zl190/md-slides
- URL: https://github.com/zl190/md-slides. Stars: 9. License: none listed. Last push 2026-02-05.
- Markdown to slides, exports PDF/PPTX/HTML via Marp or Pandoc, optional AI-generated diagrams. Useful as a fallback if the deck is text-heavy. Too small to trust; no license means no reuse rights.

### 6. Marp-based skills
- omerr/claude-skills create-marp-deck: interview phase before drafting; Marp CLI required (`npm install -g @marp-team/marp-cli`).
- mathews-tom/armory marp-slides: export to PDF, PPTX, self-contained HTML; plain .md committed to git.
- Not opened in detail. Stars and licences not checked.

## Safety vetting (summary)
- No curl|sh found in any SKILL.md read.
- No postinstall hooks declared in the SKILL.md files read. Hook scripts in proyecto26 and fcakyon were NOT inspected.
- Network: only conditional `npm install` fallbacks (anthropic pptx) and `npx -y bun` auto-install (proyecto26). Both are install-time behaviour that should be reviewed.
- Obfuscation: not assessed. Script bodies were not retrieved in this session. A proper vet requires cloning into an empty directory and reading scripts/ and hooks/ before use.
- Licensing risk: anthropics pptx is the most-starred but its licence is unclear. Do not copy its files into a commercial project without reading LICENSE.txt.

## What to borrow
1. **Story arc and structure:** anthropic pptx's create path (theme, layouts, placeholders, sections) and proyecto26's outline-first orchestrator (content discovery, structure, style, format).
2. **Render-to-PNG check loop:** openai/fcakyon slides: render_slides.py, create_montage.py, slides_test.py overflow check, detect_font.py. Also anthropic's soffice to pdftoppm loop.
3. **Hard size limits:** proyecto26's validateDeck rules (14pt floor, 6 bullets, 5 milestones, 6 cards, 15-line code). Easy to port as a lint step.
4. **Speaker notes:** require `addNotes()` on every content slide, enforced by a validator, as proyecto26 does.
5. **Text fitting:** use autoFontSize/calcTextBox-style measurement, not PptxGenJS fit options (both openai and proyecto26 agree).

## Top 2 picks
1. **openai-style slides skill (via fcakyon mirror), with the render-to-PNG loop.** Apache-2.0, clear PptxGenJS workflow, a real visual QA loop, and no install-time network calls described. Upstream location is unverified, so fetch it directly from its source repo.
2. **proyecto26/slides-ai-plugin** for enforced density and speaker-note rules. MIT. Its validateDeck and explicit size limits are the best model for a checklist. Low star count (48), and it auto-installs bun on first run, so review hooks/ before use.

Runner-up for the official route: anthropics/skills pptx, despite the top star count, because its licence is unclear and it has no visual validator beyond soffice rendering.

## Caveats
- Star counts from third-party aggregators were inconsistent and were not used. Figures above come from the GitHub API.
- Several SKILL.md files returned 404 or were not fetched. Those are flagged above.
- No scripts were downloaded or executed.
