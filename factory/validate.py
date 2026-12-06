"""Validation gauntlet for generated Harbor tasks. Produces evidence/scorecard.{json,md}.

Per task: Harbor nop (expect 0.0), Harbor oracle (expect 1.0), mutation kill rate on the
reference patch, cross-task matrix (task A's solution must NOT satisfy task B's feature tests),
novelty (feature symbols absent from upstream main), instruction/test alignment."""
import glob
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import config as C
from . import analyze, dockerx, mutate

CLONE = C.ROOT / "work" / "click"


def harbor_bin():
    return os.environ.get("HARBOR") or shutil.which("harbor") or r"D:\tools\uv-bin\harbor.exe"


def harbor_reward(task_id, agent):
    out = C.EVIDENCE / "harbor" / f"{task_id}-{agent}"
    if out.exists():
        shutil.rmtree(out, ignore_errors=True)
    cmd = [harbor_bin(), "run", "-p", str(C.TASKS / task_id), "-a", agent, "-k", "1", "-o", str(out),
           "--no-delete", "-y"]
    subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    rewards = []
    for f in glob.glob(str(out / "*" / "*" / "result.json")):
        d = json.load(open(f))
        vr = d.get("verifier_result") or {}
        rewards.append((vr.get("rewards") or {}).get("reward"))
    return rewards[0] if rewards else None


def graded(task_id, agent):
    for f in glob.glob(str(C.EVIDENCE / "harbor" / f"{task_id}-{agent}" / "**" / "grade.json"), recursive=True):
        return json.load(open(f))
    return {}


def novelty(task_id):
    meta = json.loads((C.DRAFTS / task_id / "meta.json").read_text())
    subprocess.run(["git", "-C", CLONE, "fetch", "-q", "origin"], capture_output=True)
    ref = "origin/main"
    hits = {}
    for sym in meta.get("novelty_symbols", []):
        r = subprocess.run(["git", "-C", CLONE, "grep", "-n", "-F", sym, ref, "--", "src"],
                           capture_output=True, text=True)
        hits[sym] = len(r.stdout.splitlines())
    head = subprocess.run(["git", "-C", CLONE, "rev-parse", "--short", ref], capture_output=True,
                          text=True).stdout.strip()
    return {"upstream_ref": f"{ref}@{head}", "symbol_hits": hits, "absent_upstream": not any(hits.values())}


def alignment(task_id):
    """Every public click.<name> / keyword the tests exercise must be named in instruction.md."""
    instr = (C.DRAFTS / task_id / "instruction.md").read_text()
    tests = "\n".join(p.read_text() for p in (C.DRAFTS / task_id / "tests").glob("*.py"))
    names = set(re.findall(r"click\.([A-Za-z_]\w*)", tests))
    # public API that already exists in click (used as scaffolding by the tests)
    scaffold = {"command", "group", "option", "argument", "echo", "style", "Context", "Group", "Option",
                "BadParameter", "UsageError", "testing", "types", "Command", "Argument", "Path", "get_current_context", "prompt", "confirm", "Choice"}
    kwargs = set(re.findall(r"\b(conflicts_with|requires|help_group|aliases|align|gap|separator)\b", tests))
    missing = sorted(n for n in (names - scaffold) | kwargs if n not in instr)
    return {"undocumented_names": missing, "ok": not missing}


def cross_matrix(ids):
    """matrix[A][B] = number of B's fail_to_pass tests that pass with only A's patch applied."""
    f2p = {i: json.loads((C.TASKS / i / "tests" / "fail_to_pass.json").read_text()) for i in ids}
    m = {}
    for a in ids:
        m[a] = {}
        for b in ids:
            if a == b:
                continue
            out = dockerx.run_pytest(patch=C.DRAFTS / a / "solution.patch", feature_dir=C.DRAFTS / b / "tests",
                                     pytest_args=("tests/_feature",))
            m[a][b] = sum(out.get(t) == "passed" for t in f2p[b])
    return m


def task_stats(task_id):
    d = C.DRAFTS / task_id
    patch = (d / "solution.patch").read_text()
    add = sum(1 for l in patch.splitlines() if l.startswith("+") and not l.startswith("+++"))
    f2p = json.loads((C.TASKS / task_id / "tests" / "fail_to_pass.json").read_text())
    p2p = json.loads((C.TASKS / task_id / "tests" / "pass_to_pass.json").read_text())
    instr = (d / "instruction.md").read_text()
    reqs = len(re.findall(r"^\d+\. ", instr, re.M))
    return {"patch_added_lines": add, "files_touched": len(re.findall(r"^\+\+\+ b/", patch, re.M)),
            "requirements": reqs, "instruction_words": len(instr.split()),
            "f2p": len(f2p), "p2p": len(p2p)}


def validate(ids, do_mutation=True, do_cross=True, do_harbor=True):
    C.EVIDENCE.mkdir(exist_ok=True)
    analyze.bootstrap()  # work/click is git-ignored: fetch it on a fresh clone
    card = {"base_tag": C.BASE_TAG, "base_commit": C.BASE_COMMIT, "tasks": {}}
    for i in ids:
        row = {"stats": task_stats(i), "novelty": novelty(i), "alignment": alignment(i)}
        if do_harbor:
            row["harbor_nop"] = harbor_reward(i, "nop")
            row["harbor_oracle"] = harbor_reward(i, "oracle")
            row["nop_detail"] = graded(i, "nop")
            row["oracle_detail"] = graded(i, "oracle")
        if do_mutation:
            row["mutation"] = mutate.run(i)
        card["tasks"][i] = row
        print(i, {k: row[k] for k in ("harbor_nop", "harbor_oracle") if k in row},
              row.get("mutation", {}).get("kill_rate"), flush=True)
    if do_cross:
        card["cross_matrix"] = cross_matrix(ids)
    (C.EVIDENCE / "scorecard.json").write_text(json.dumps(card, indent=1))
    (C.EVIDENCE / "scorecard.md").write_text(markdown(card), encoding="utf-8")
    return card


def markdown(card):
    L = [f"# Validation scorecard (click {card['base_tag']} @ `{card['base_commit']}`)", "",
         "| task | family | f2p | p2p | nop | oracle | mutants killed | upstream-absent | aligned |",
         "|---|---|---|---|---|---|---|---|---|"]
    for i, r in card["tasks"].items():
        meta = json.loads((C.DRAFTS / i / "meta.json").read_text())
        mu = r.get("mutation")
        mt = f"{mu['killed']}/{mu['total']} ({mu['kill_rate']:.0%})" if mu and mu["total"] else "n/a"
        L.append(f"| {i} | {meta['family']} | {r['stats']['f2p']} | {r['stats']['p2p']} | "
                 f"{r.get('harbor_nop')} | {r.get('harbor_oracle')} | {mt} | "
                 f"{'yes' if r['novelty']['absent_upstream'] else 'NO'} | {'yes' if r['alignment']['ok'] else 'NO'} |")
    cm = card.get("cross_matrix")
    if cm:
        ids = list(card["tasks"])
        L += ["", "## Cross-task matrix", "",
              "Rows apply task A's reference patch; cells count how many of task B's feature tests then pass "
              "(0 = tasks are genuinely different).", "",
              "| patch \\ tests | " + " | ".join(ids) + " |", "|---|" + "---|" * len(ids)]
        for a in ids:
            L.append(f"| {a} | " + " | ".join("-" if a == b else str(cm[a][b]) for b in ids) + " |")
    L += ["", "## Surviving mutants (review for equivalence)", ""]
    for i, r in card["tasks"].items():
        for s in (r.get("mutation") or {}).get("survivors", []):
            L.append(f"- `{i}` {s['file']}:{s['line']} {s['kind']}: `{s['old'].strip()}` -> `{s['new'].strip()}`")
    return "\n".join(L) + "\n"
