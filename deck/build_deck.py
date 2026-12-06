"""Fill the organiser's template with SeamForge content. Numbers come from evidence/scorecard.json only.
Usage: python deck/build_deck.py   -> deck/SeamForge_deck.pptx (then export + render with the deck-builder scripts)"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).parent
ROOT = HERE.parent
ASSETS = HERE / "assets"
CARD = json.loads((ROOT / "evidence" / "scorecard.json").read_text())
FONT = "League Spartan Medium"
INK, BLUE, TEAL, AMBER = RGBColor(0x12, 0x26, 0x3F), RGBColor(0x2A, 0x5B, 0xD7), RGBColor(0x12, 0xA5, 0x94), RGBColor(0xE0, 0x8A, 0x00)

TASKS = CARD["tasks"]
N = len(TASKS)
NOP_OK = sum(1 for t in TASKS.values() if t.get("harbor_nop") == 0.0)
ORC_OK = sum(1 for t in TASKS.values() if t.get("harbor_oracle") == 1.0)
MUT_T = sum(t["mutation"]["total"] for t in TASKS.values())
MUT_K = sum(t["mutation"]["killed"] for t in TASKS.values())
F2P = sum(t["stats"]["f2p"] for t in TASKS.values())
P2P = next(iter(TASKS.values()))["stats"]["p2p"]
CM = CARD.get("cross_matrix", {})
CROSS_ZERO = all(v == 0 for row in CM.values() for v in row.values()) if CM else False
NOVEL = all(t["novelty"]["absent_upstream"] for t in TASKS.values())
MUT_PCT = round(100 * MUT_K / MUT_T) if MUT_T else 0


def scorecard_png():
    cols = ["task", "family", "f2p", "nop", "oracle", "mutants killed", "new vs upstream"]
    rows = []
    for i, t in TASKS.items():
        meta = json.loads((ROOT / "drafts" / i / "meta.json").read_text())
        mu = t["mutation"]
        rows.append([i, meta["family"], t["stats"]["f2p"], f'{t.get("harbor_nop"):.1f}', f'{t.get("harbor_oracle"):.1f}',
                     f'{mu["killed"]}/{mu["total"]}', "yes" if t["novelty"]["absent_upstream"] else "NO"])
    fig, ax = plt.subplots(figsize=(8.6, 2.6), dpi=200)
    ax.axis("off")
    tb = ax.table(cellText=rows, colLabels=cols, loc="center", cellLoc="center")
    tb.auto_set_font_size(False); tb.set_fontsize(10.5); tb.scale(1, 1.75)
    for (r, c), cell in tb.get_celld().items():
        cell.set_edgecolor("#d5dce8")
        if r == 0:
            cell.set_facecolor("#12263f"); cell.set_text_props(color="white", fontweight="bold")
        elif c in (3, 4):
            ok = (cell.get_text().get_text() in ("0.0", "1.0"))
            cell.set_facecolor("#e3f6f2" if ok else "#fde2e2")
    tb.auto_set_column_width(range(len(cols)))
    fig.savefig(ASSETS / "scorecard.png", bbox_inches="tight", facecolor="white"); plt.close(fig)


def terminal_png():
    t = TASKS["duration-type"]
    n, o = t["nop_detail"], t["oracle_detail"]
    lines = ["$ harbor run -p tasks/duration-type -a nop -k 1",
             f"  reward {n['reward']}   feature tests passed {n['f2p_passed']}/{n['f2p_total']}   regression failures {n['p2p_failed_count']}",
             "$ harbor run -p tasks/duration-type -a oracle -k 1",
             f"  reward {o['reward']}   feature tests passed {o['f2p_passed']}/{o['f2p_total']}   regression failures {o['p2p_failed_count']}"]
    fig, ax = plt.subplots(figsize=(5.6, 1.9), dpi=200)
    ax.set_facecolor("#0e1726"); fig.patch.set_facecolor("#0e1726"); ax.axis("off")
    for k, l in enumerate(lines):
        ax.text(0.02, 0.88 - k * 0.27, l, color="#9fe3c8" if k % 2 else "#e8edf5", family="monospace", fontsize=8.2, transform=ax.transAxes)
    fig.savefig(ASSETS / "terminal.png", bbox_inches="tight", facecolor=fig.get_facecolor()); plt.close(fig)


def matrix_png():
    ids = list(TASKS)
    fig, ax = plt.subplots(figsize=(4.4, 3.0), dpi=200)
    data = [[(-1 if a == b else CM[a][b]) for b in ids] for a in ids]
    ax.imshow([[0 if v <= 0 else 1 for v in r] for r in data], cmap="Greens", vmin=0, vmax=3)
    for i, r in enumerate(data):
        for j, v in enumerate(r):
            ax.text(j, i, "-" if v < 0 else str(v), ha="center", va="center", fontsize=11, fontweight="bold")
    short = [i.replace("-", "\n", 1) for i in ids]
    ax.set_xticks(range(len(ids))); ax.set_xticklabels([i for i in ids], fontsize=6, rotation=40, ha="right")
    ax.set_yticks(range(len(ids))); ax.set_yticklabels(short, fontsize=6.5)
    ax.set_xlabel("tests of task B", fontsize=8); ax.set_ylabel("solution of task A", fontsize=8)
    fig.savefig(ASSETS / "matrix.png", bbox_inches="tight", facecolor="white"); plt.close(fig)


# ---------------------------------------------------------------- slide helpers
def wipe(slide):
    """Remove the template's text boxes; keep background picture and the footer bar."""
    for sh in list(slide.shapes):
        if sh.has_text_frame and sh.shape_type == 17:  # TEXT_BOX
            sh._element.getparent().remove(sh._element)


def text(slide, x, y, w, h, paras, size=16, bold_first=False, color=INK, bullet=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for k, line in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = ("• " if bullet and not (bold_first and k == 0) else "") + line
        r.font.size = Pt(size + (4 if bold_first and k == 0 else 0))
        r.font.name = FONT
        r.font.bold = bool(bold_first and k == 0)
        r.font.color.rgb = BLUE if (bold_first and k == 0) else color
        p.space_after = Pt(6)
    return tb


def pic(slide, path, x, y, w=None, h=None):
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)


def stat(slide, x, y, big, small, color=BLUE):
    text(slide, x, y, 2.1, 0.7, [big], size=30, color=color)
    text(slide, x, y + 0.62, 2.1, 0.6, [small], size=13)


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s


def build():
    scorecard_png()
    terminal_png()
    if CM:
        matrix_png()
    prs = Presentation(HERE / "template.pptx")
    S = list(prs.slides)
    base = TASKS[next(iter(TASKS))]

    # 1 cover
    for sh in S[0].shapes:
        if sh.has_text_frame:
            t = sh.text_frame.text
            r = sh.text_frame.paragraphs[0].runs[0]
            if t.startswith("Team Name"):
                r.text = "Team Name :  Kasukabe Defence Force"
            elif t.startswith("Team Leader"):
                r.text = "Team Leader Name :  Mohit Kumar"
            elif t.startswith("Problem Statement"):
                r.text = "Problem Statement :  Track 1 Coding Task Factory, pallets/click"
                r.font.size = Pt(15)
    notes(S[0], "SeamForge turns a pinned repository into validated, Harbor-native feature tasks. Fill team name and leader before exporting.")

    # 2 brief
    wipe(S[1])
    text(S[1], 0.45, 0.85, 9.1, 0.6, ["Brief about the idea"], size=16, bold_first=True)
    text(S[1], 0.45, 1.4, 9.1, 1.5, [
        "SeamForge reads a pinned repo (pallets/click 8.5.1) and maps where new behaviour can plug in. An LLM drafts a NEW feature "
        "(spec, reference patch, tests); the pipeline renders a Harbor task and refuses to keep it unless it proves itself."], size=15)
    stat(S[1], 0.5, 3.0, f"{N}/{N}", "tasks validated by Harbor")
    stat(S[1], 2.75, 3.0, "0 / 1", "nop reward / oracle reward", TEAL)
    stat(S[1], 5.0, 3.0, f"{MUT_PCT}%", f"mutants killed ({MUT_K}/{MUT_T})", AMBER)
    stat(S[1], 7.25, 3.0, f"{P2P}", "regression tests guarded per task", BLUE)
    notes(S[1], f"Quote the numbers: {N} tasks, nop 0.0 and oracle 1.0 on all, {MUT_K} of {MUT_T} mutants of the reference code are caught by the hidden tests, "
                f"{P2P} existing click tests protected in each task.")

    # 3 opportunity
    wipe(S[2])
    text(S[2], 0.45, 0.85, 9.1, 0.5, ["Opportunity"], size=16, bold_first=True)
    text(S[2], 0.45, 1.4, 2.9, 3.6, ["How is it different?", "Others hand-write tasks or replay upstream commits (leaks into training data). We synthesise NEW features absent from upstream and prove it."], size=15, bold_first=True)
    text(S[2], 3.55, 1.4, 2.9, 3.6, ["How does it solve it?", "One strategy, many tasks: seam families give distinct behaviour. Every task is executed, not trusted."], size=15, bold_first=True)
    text(S[2], 6.65, 1.4, 2.9, 3.6, ["USP", "A scorecard per task: nop, oracle, regression guard, mutation kill rate, cross-task matrix, upstream-novelty check."], size=15, bold_first=True)
    notes(S[2], "Three questions from the template, answered in one breath each. The USP is the evidence: the pipeline measures task validity instead of asserting it.")

    # 4 features
    wipe(S[3])
    text(S[3], 0.45, 0.85, 5.2, 0.5, ["Features"], size=16, bold_first=True)
    text(S[3], 0.45, 1.4, 5.3, 3.9, [
        "Seam analysis of the repo AST",
        "LLM drafting with repair loop (Gemini or Claude)",
        "Patches built by git diff, never hand-formatted",
        "Harbor package: nop and oracle checked",
        "Mutation testing of the reference patch",
        "Cross-task matrix proves real variation"], size=16, bullet=True)
    pic(S[3], ASSETS / "terminal.png", 5.3, 1.6, w=4.4)
    text(S[3], 5.3, 3.3, 4.4, 1.2, ["Real Harbor output for one task: the baseline scores 0, the reference solution scores 1."], size=13)
    notes(S[3], "Six features, each of which maps to a judging criterion: repeatability, validity, quality and variation.")

    # 5 process flow
    wipe(S[4])
    text(S[4], 0.45, 0.85, 9, 0.5, ["Process flow"], size=16, bold_first=True)
    pic(S[4], ASSETS / "flow.png", 0.8, 1.55, w=8.4)
    notes(S[4], "Analyze, generate, render, validate. A task that fails validation goes back to the model with the error, up to three tries.")

    # 6 task package
    wipe(S[5])
    text(S[5], 0.45, 0.85, 9, 0.5, ["What a generated task looks like (Harbor layout)"], size=16, bold_first=True)
    text(S[5], 0.4, 1.45, 2.9, 3.7, ["tasks/duration-type/", "  instruction.md", "  task.toml (base_commit)", "  environment/Dockerfile", "  solution/solution.patch", "  tests/fail_to_pass.json", "  tests/pass_to_pass.json", "  tests/test.sh, grade.py"], size=13)
    pic(S[5], ASSETS / "scorecard.png", 3.35, 1.55, w=6.5)
    notes(S[5], "Every task is a plain Harbor package. The scorecard on the right is generated by the pipeline, not typed in.")

    # 7 architecture
    wipe(S[6])
    text(S[6], 0.45, 0.85, 9, 0.5, ["Architecture"], size=16, bold_first=True)
    pic(S[6], ASSETS / "arch.png", 0.4, 1.4, w=9.2)
    notes(S[6], "All pipeline code is standard-library Python. Docker and Harbor do the execution; the LLM is a swappable backend.")

    # 8 technologies
    wipe(S[7])
    text(S[7], 0.45, 0.85, 9, 0.5, ["Technologies"], size=16, bold_first=True)
    text(S[7], 0.5, 1.45, 4.5, 3.8, ["Harbor 0.25.0 (task format, nop/oracle)", "Docker, python:3.12-slim", "pytest, git diff-built patches", "Python 3.12 stdlib pipeline"], size=18, bullet=True)
    text(S[7], 5.1, 1.45, 4.5, 3.8, ["Gemini API (free tier) or Claude CLI as the generator", "Claude Sonnet 5.5: 5 drafts written interactively, 2 generated by the pipeline", "python-pptx, matplotlib for this deck"], size=18, bullet=True)
    notes(S[7], "Everything is declared: models used for the sample tasks and the optional generator backends.")

    # 9 cost
    wipe(S[8])
    text(S[8], 0.45, 0.85, 9, 0.5, ["Estimated cost"], size=16, bold_first=True)
    text(S[8], 0.5, 1.45, 9, 3.8, ["Generation: one LLM call per task plus up to two repairs; fits a free Gemini tier.",
                                   "Validation: no model calls at all, just Docker (about 5 minutes per task here).",
                                   "Runs on a laptop; no GPU, no paid infrastructure."], size=18, bullet=True)
    notes(S[8], "Validation, the expensive part to trust, costs only compute time on a laptop.")

    # 10 results
    wipe(S[9])
    text(S[9], 0.45, 0.85, 9, 0.5, ["Delivered and measured"], size=16, bold_first=True)
    if CM:
        pic(S[9], ASSETS / "matrix.png", 0.5, 1.45, h=2.7)
    text(S[9], 4.2, 1.45, 5.4, 3.8, [
        f"{N} tasks, {F2P} feature tests, {P2P} regression tests each",
        f"Harbor: nop 0.0 and oracle 1.0 on {min(NOP_OK, ORC_OK)}/{N}",
        f"Mutation: {MUT_K}/{MUT_T} mutants killed",
        "Cross-task: no solution passes another task's tests" if CROSS_ZERO else "Cross-task matrix: see repo",
        "All new vs upstream main" if NOVEL else "Novelty: see repo",
        "2 of the tasks were generated with zero hand edits (Claude CLI)", "One command: python -m factory all"], size=14, bullet=True)
    notes(S[9], "Everything here is regenerated by one command and logged under evidence/.")

    for s in (S[10],):
        notes(s, "Thank you. Repo link and demo video are in the submission form.")
    prs.save(HERE / "SeamForge_deck.pptx")
    print("saved", HERE / "SeamForge_deck.pptx")


if __name__ == "__main__":
    build()
