"""CLI: python -m factory <analyze|generate FAMILY|render|validate|all> [task ids]
  analyze   map click seams
  generate  LLM drafts a NEW task for FAMILY (param-type, option-semantics, ...)
  render    drafts/<id> -> tasks/<id> (Harbor package; f2p/p2p computed by running Docker)
  validate  Harbor nop/oracle + mutation + cross-task + novelty + alignment -> evidence/scorecard.md
  all       render + validate everything in drafts/ (no API key needed)"""
import sys

from . import config as C
from . import analyze, generate, render, validate


def ids(args):
    return args or sorted(p.name for p in C.DRAFTS.iterdir() if (p / "meta.json").exists())


def main():
    cmd, *args = sys.argv[1:] or ["help"]
    if cmd == "render":
        for i in ids(args):
            render.render(i)
    elif cmd == "validate":
        validate.validate(ids(args))
    elif cmd == "analyze":  # map extension seams -> evidence/seams.json
        analyze.scan()
    elif cmd == "generate":  # LLM backend needed: GEMINI_API_KEY or the claude CLI
        generate.generate(args[0])
    elif cmd == "all":  # render everything, then run the full gauntlet
        for i in ids(args):
            render.render(i)
        validate.validate(ids(args))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
