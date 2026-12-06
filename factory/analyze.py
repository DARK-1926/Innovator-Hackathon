"""Stage 1: map click's extension seams (where a *new* feature can plug in) from its AST.

Output (evidence/seams.json) groups seams by feature family; the generator uses it to pick
distinct targets so tasks differ in behaviour, not wording."""
import ast
import json
import subprocess

from . import config as C

CLONE = C.ROOT / "work" / "click"
FAMILIES = {
    "param-type": ("types.py", lambda c: c.endswith("ParamType") or c in ("Choice", "DateTime", "File", "Path", "Tuple")),
    "option-semantics": ("core.py", lambda c: c in ("Option", "Parameter", "Argument")),
    "command-routing": ("core.py", lambda c: c in ("Group", "Command", "Context")),
    "output-helper": ("termui.py", None),
    "help-formatting": ("formatting.py", None),
    "testing-utility": ("testing.py", None),
    "shell-completion": ("shell_completion.py", None),
}


def bootstrap():
    """Clone click at the pinned base commit (idempotent)."""
    if not CLONE.exists():
        CLONE.parent.mkdir(exist_ok=True)
        subprocess.run(["git", "clone", "-q", C.REPO_URL, str(CLONE)], check=True)
    subprocess.run(["git", "-C", CLONE, "config", "core.autocrlf", "false"], check=True)
    subprocess.run(["git", "-C", CLONE, "checkout", "-q", "-f", C.BASE_COMMIT], check=True)


def scan():
    bootstrap()
    seams = {}
    for fam, (fname, pred) in FAMILIES.items():
        tree = ast.parse((CLONE / "src" / "click" / fname).read_text())
        items = []
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and (pred is None or pred(node.name)):
                methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef) and not n.name.startswith("__")]
                items.append({"kind": "class", "name": node.name, "line": node.lineno, "methods": methods[:25]})
            elif isinstance(node, ast.FunctionDef) and pred is None and not node.name.startswith("_"):
                args = [a.arg for a in node.args.args + node.args.kwonlyargs]
                items.append({"kind": "function", "name": node.name, "line": node.lineno, "args": args})
        seams[fam] = {"file": f"src/click/{fname}", "items": items}
    C.EVIDENCE.mkdir(exist_ok=True)
    (C.EVIDENCE / "seams.json").write_text(json.dumps(seams, indent=1))
    return seams


def source_excerpt(family, max_chars=45000):
    """Source of the family's classes/functions (not the file head), so edits can target them exactly."""
    fname, pred = FAMILIES[family]
    text = (CLONE / "src" / "click" / fname).read_text()
    if pred is None:
        return text[:max_chars]
    tree = ast.parse(text)
    parts = [ast.get_source_segment(text, n) for n in tree.body if isinstance(n, ast.ClassDef) and pred(n.name)]
    return chr(10).join(parts)[:max_chars]
