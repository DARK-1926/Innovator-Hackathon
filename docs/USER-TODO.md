# What only you must do by hand

1. **Cover slide**: done (team Kasukabe Defence Force, leader Mohit Kumar); rebuilt automatically from `deck/build_deck.py`.
   `python deck/build_deck.py`, then export with the deck-builder scripts (see README of the skill) or open
   `deck/SeamForge_deck.pptx` in PowerPoint and edit the two fields directly, then File > Export > PDF (keep < 5 MB; it is ~0.5 MB).
2. **Record the demo video** with `docs/demo-script.md`; upload (unlisted YouTube / Drive link).
3. **Create the public GitHub repo and push** (I did not): `D:\innodata-hack` is committed locally. Make sure `work/` (click clone) stays ignored.
   Tell me when you want me to run the push commands.
4. **Optional**: set `GEMINI_API_KEY` yourself with `setx GEMINI_API_KEY "<key>"` (free key from aistudio.google.com) to demo `python -m factory generate <family>`.
5. **Submit the form** at hack2skill: Challenge = Coding Task Factory; Prototype Brief and Technology Stack from `docs/form-text.md`;
   repo link; video link; deck PDF `deck/SeamForge_deck.pdf`.
6. Before submitting, do one clean-checkout test: clone your pushed repo into another folder and run `python -m factory all` (about 25 min).
7. Kit change (`D:\Harness Hackathons\kit\packs\web\.claude\skills\deck-builder`) is NOT committed; say the word if you want it committed.
8. **Before you push**: every commit I made is authored as `mohit <your Gmail>`; that email becomes public once pushed. If you do not want that,
   set your GitHub noreply address first: `git config user.email "<id>+<username>@users.noreply.github.com"` and rewrite the commits (ask me, I will do it).
9. Leftover test folders `D:\fresh-clone-test-1` and `D:\fresh-clone-test-2` (fresh-clone checks) can be deleted by you.
10. `harbor lint` reports one note per task, `shared-verifier`: our verifier runs the hidden tests inside the solver's own container (it must, to test their code), so `environment_mode = "shared"` is deliberate. Output is in `evidence/harbor-lint.txt`.
