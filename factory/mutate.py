"""Mutation testing of a task's reference patch.

Mutants are generated only on the lines the reference patch ADDS (so we test the feature tests,
not click's own suite). Every mutant is applied on top of the patched tree inside the baseline
image and the task's hidden feature tests are run; a mutant is "killed" if any feature test fails.
Survivors are reported (some are equivalent mutants; we list them so a human can judge)."""
import ast
import json
import re
import subprocess
import tempfile
from pathlib import Path

from . import config as C
from . import dockerx

CLONE = C.ROOT / "work" / "click"

SWAPS = [
    (r"==", "!=", "eq->ne"), (r"!=", "==", "ne->eq"),
    (r" <= ", " > ", "le->gt"), (r" >= ", " < ", "ge->lt"),
    (r" < ", " >= ", "lt->ge"), (r" > ", " <= ", "gt->le"),
    (r" and ", " or ", "and->or"), (r" or ", " and ", "or->and"),
    (r"\bnot ", "", "drop-not"),
    (r"\bTrue\b", "False", "True->False"), (r"\bFalse\b", "True", "False->True"),
    (r"\bin\b", "not in", "in->not-in"),
]


def added_lines(patch_text):
    """{file: [new_line_numbers]} of added lines in a unified diff."""
    out, cur, ln = {}, None, 0
    for raw in patch_text.splitlines():
        if raw.startswith("+++ b/"):
            cur = raw[6:]
            out[cur] = []
        elif raw.startswith("@@"):
            ln = int(re.search(r"\+(\d+)", raw).group(1)) - 1
        elif cur and raw.startswith("+") and not raw.startswith("+++"):
            ln += 1
            out[cur].append(ln)
        elif cur and not raw.startswith("-") and not raw.startswith("\\"):
            ln += 1
    return {f: v for f, v in out.items() if f.endswith(".py") and f.startswith("src/")}


def docstring_lines(source):
    skip = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Expr) and isinstance(getattr(node, "value", None), ast.Constant) \
                and isinstance(node.value.value, str):
            skip.update(range(node.lineno, node.end_lineno + 1))
    return skip


def candidates(line):
    s = line.strip()
    if not s or s.startswith(("#", "def ", "class ", "@", "import ", "from ", "raise ", "assert ")):
        return
    for pat, rep, kind in SWAPS:
        m = re.search(pat, line)
        if m and not (kind == "in->not-in" and " in " not in line):
            yield kind, line[: m.start()] + rep + line[m.end():]
    m = re.match(r"(\s*)return (?!None\b)(.+)$", line)
    if m:
        yield "return->None", f"{m.group(1)}return None"
    m = re.search(r"(?<![\w.'\"\[])(\d+)(?![\w.'\"\]])", line)
    if m and "str" not in line:
        yield "const+1", line[: m.start()] + str(int(m.group(1)) + 1) + line[m.end():]
    if re.match(r"\s+[\w.\[\]\"']+(\s*[-+]?=|\.\w+\()", line) and line.count("(") == line.count(")") \
            and not s.endswith((":", ",", "(", "[", "{")):
        yield "delete-stmt", re.match(r"\s*", line).group(0) + "pass"


def generate(task_id, cap=40):
    patch = (C.DRAFTS / task_id / "solution.patch").resolve()
    subprocess.run(["git", "-C", CLONE, "checkout", "-q", "--", "."], check=True)
    subprocess.run(["git", "-C", CLONE, "apply", patch], check=True)
    try:
        mutants = []
        for rel, lines in added_lines(patch.read_text()).items():
            src = (CLONE / rel).read_text()
            all_lines = src.splitlines()
            skip = docstring_lines(src)
            for ln in lines:
                if ln in skip or ln > len(all_lines):
                    continue
                old = all_lines[ln - 1]
                for kind, new in candidates(old):
                    mutated = all_lines[: ln - 1] + [new] + all_lines[ln:]
                    try:
                        compile("\n".join(mutated) + "\n", rel, "exec")
                    except SyntaxError:
                        continue
                    mutants.append({"file": rel, "line": ln, "old": old, "new": new, "kind": kind})
    finally:
        subprocess.run(["git", "-C", CLONE, "checkout", "-q", "--", "."], check=True)
    if len(mutants) > cap:  # deterministic, evenly spread sample
        step = len(mutants) / cap
        mutants = [mutants[int(i * step)] for i in range(cap)]
    return mutants


RUNNER = r'''
import json, subprocess, sys
mutants = json.load(open("/mut/mutants.json"))
res = []
for m in mutants:
    path = "/app/" + m["file"]
    lines = open(path).read().split("\n")
    assert lines[m["line"] - 1] == m["old"], (m, lines[m["line"] - 1])
    lines[m["line"] - 1] = m["new"]
    open(path, "w").write("\n".join(lines))
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider",
                        "tests/_feature"], cwd="/app", capture_output=True, text=True, timeout=300)
    lines[m["line"] - 1] = m["old"]
    open(path, "w").write("\n".join(lines))
    m = dict(m, killed=r.returncode != 0)
    res.append(m)
json.dump(res, open("/mut/result.json", "w"))
'''


def run(task_id, cap=40):
    mutants = generate(task_id, cap)
    work = Path(tempfile.mkdtemp(prefix="mut-"))
    (work / "mutants.json").write_text(json.dumps(mutants))
    (work / "runner.py").write_text(RUNNER, newline="\n")
    dockerx.ensure_image()
    cmd = ["docker", "run", "--rm", "-v", f"{work}:/mut",
           "-v", f"{(C.DRAFTS / task_id / 'solution.patch').resolve()}:/p.patch:ro",
           "-v", f"{(C.DRAFTS / task_id / 'tests').resolve()}:/feat:ro", C.IMAGE, "bash", "-c",
           "cd /app && git apply --whitespace=nowarn /p.patch && mkdir -p tests/_feature && "
           "cp /feat/*.py tests/_feature/ && python /mut/runner.py"]
    r = dockerx.sh(*cmd, timeout=3000)
    if r.returncode:
        raise RuntimeError(r.stdout + r.stderr)
    res = json.loads((work / "result.json").read_text())
    killed = sum(m["killed"] for m in res)
    return {"total": len(res), "killed": killed,
            "kill_rate": round(killed / len(res), 3) if res else None,
            "survivors": [m for m in res if not m["killed"]]}
