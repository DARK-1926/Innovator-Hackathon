"""Draw the flow + architecture diagrams used in the deck (flat colours, 2x resolution)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path

OUT = Path(__file__).parent / "assets"
INK, BLUE, TEAL, AMBER, GREY, WHITE = "#12263f", "#2a5bd7", "#12a594", "#f2a900", "#e8edf5", "#ffffff"


def box(ax, x, y, w, h, title, sub="", fc=BLUE, tc=WHITE):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec="none"))
    ax.text(x + w / 2, y + h * (0.62 if sub else 0.5), title, ha="center", va="center", color=tc, fontsize=11.5, fontweight="bold")
    if sub:
        ax.text(x + w / 2, y + h * 0.26, sub, ha="center", va="center", color=tc, fontsize=10.5)


def arrow(ax, x1, y1, x2, y2, style="-|>", color=INK, rad=0.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=18, lw=2, color=color,
                                 connectionstyle=f"arc3,rad={rad}"))


def canvas(w=10, h=3.6):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, w); ax.set_ylim(-0.4, h); ax.axis("off")
    return fig, ax


def flow():
    fig, ax = canvas(10, 3.4)
    steps = [("1  Analyze", "AST seams of\nthe pinned repo", BLUE), ("2  Generate", "LLM drafts feature:\nspec + patch + tests", BLUE),
             ("3  Render", "Harbor task package\nf2p / p2p computed", TEAL), ("4  Validate", "nop=0  oracle=1\nmutants, cross-task", TEAL)]
    x = 0.15
    for t, s, c in steps:
        box(ax, x, 1.1, 2.2, 1.5, t, s, c); x += 2.45
    for i in range(3):
        arrow(ax, 0.15 + 2.2 + 2.45 * i + 0.03, 1.85, 0.15 + 2.45 * (i + 1) - 0.03, 1.85)
    arrow(ax, 8.0, 1.05, 3.5, 1.05, color=AMBER, rad=-0.25)
    ax.text(5.75, -0.15, "repair loop: failures go back to the model (max 3 tries)", ha="center", color=AMBER, fontsize=12, fontweight="bold")
    ax.text(5, 3.1, "SeamForge: one reusable strategy, 5 distinct validated tasks", ha="center", color=INK, fontsize=14, fontweight="bold")
    fig.savefig(OUT / "flow.png", bbox_inches="tight", facecolor=WHITE); plt.close(fig)


def arch():
    fig, ax = canvas(10, 4.2)
    box(ax, 0.2, 2.9, 2.3, 0.9, "click @ 8.5.1", "pinned commit cf19179", GREY, INK)
    box(ax, 3.0, 2.9, 2.0, 0.9, "factory/analyze", "seams.json", BLUE)
    box(ax, 5.4, 2.9, 2.0, 0.9, "factory/generate", "Gemini / Claude", BLUE)
    box(ax, 7.8, 2.9, 2.0, 0.9, "drafts/<id>", "spec, patch, tests", AMBER, INK)
    box(ax, 0.2, 1.1, 2.3, 1.0, "factory/render", "Harbor package", TEAL)
    box(ax, 3.0, 1.1, 2.0, 1.0, "Docker", "python:3.12 + click", GREY, INK)
    box(ax, 5.4, 1.1, 2.0, 1.0, "Harbor 0.25", "nop + oracle", TEAL)
    box(ax, 7.8, 1.1, 2.0, 1.0, "factory/validate", "mutation, matrix", TEAL)
    for a, b in [(2.5, 3.0), (5.0, 5.4), (7.4, 7.8)]:
        arrow(ax, a + 0.03, 3.35, b - 0.03, 3.35)
    arrow(ax, 8.8, 2.9, 1.6, 2.1, color=INK, rad=0.0)
    for a, b in [(2.5, 3.0), (5.0, 5.4), (7.4, 7.8)]:
        arrow(ax, a + 0.03, 1.6, b - 0.03, 1.6)
    ax.add_patch(FancyBboxPatch((0.2, 0.1), 9.6, 0.55, boxstyle="round,pad=0.02,rounding_size=0.1", fc=GREY, ec="none"))
    ax.text(5, 0.38, "output: tasks/<id>/ (instruction.md, task.toml, environment/, solution/, tests/)   +   evidence/scorecard.md",
            ha="center", va="center", color=INK, fontsize=11.5, fontweight="bold")
    fig.savefig(OUT / "arch.png", bbox_inches="tight", facecolor=WHITE); plt.close(fig)


if __name__ == "__main__":
    flow(); arch(); print("ok")
