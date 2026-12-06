"""Render a draft (instruction + solution.patch + feature tests) into a Harbor task package,
computing fail_to_pass / pass_to_pass by actually executing baseline and reference."""
import json
import shutil

from . import config as C
from . import dockerx

BASELINE_CACHE = C.EVIDENCE / "baseline_outcomes.json"


def baseline_outcomes():
    if BASELINE_CACHE.exists():
        return json.loads(BASELINE_CACHE.read_text())
    C.EVIDENCE.mkdir(exist_ok=True)
    out = dockerx.run_pytest()
    BASELINE_CACHE.write_text(json.dumps(out, indent=0))
    return out


def task_toml(meta):
    return f'''schema_version = "1.4"
artifacts = []

[task]
name = "innodata/click-{meta["id"]}"
version = "1.0.0"
description = "{meta["title"]}"
authors = []
keywords = ["click", "feature", "{meta["family"]}"]

[metadata]
repository = "{C.REPO_URL.removesuffix(".git")}"
repository_license = "BSD-3-Clause"
base_tag = "{C.BASE_TAG}"
base_commit = "{C.BASE_COMMIT}"
language = "python"
test_runner = "pytest"
task_type = "feature"
family = "{meta["family"]}"
difficulty = "{meta["difficulty"]}"

[verifier]
timeout_sec = 900.0
environment_mode = "shared"

[agent]
timeout_sec = 1800.0

[environment]
network_mode = "public"
build_timeout_sec = 900.0
os = "linux"
'''


def render(draft_id):
    draft = C.DRAFTS / draft_id
    meta = json.loads((draft / "meta.json").read_text())
    feat = draft / "tests"
    base = baseline_outcomes()
    base_pass = sorted(k for k, v in base.items() if v == "passed")
    nop = dockerx.run_pytest(feature_dir=feat, pytest_args=("tests/_feature",))
    orc = dockerx.run_pytest(patch=draft / "solution.patch", feature_dir=feat, pytest_args=("tests",))
    f2p = sorted(k for k, v in orc.items() if k.startswith("tests/_feature/") and v == "passed"
                 and nop.get(k) != "passed")
    ids_all_feature = [k for k in orc if k.startswith("tests/_feature/")]
    stuck = [k for k in ids_all_feature if orc[k] != "passed"]
    p2p = [k for k in base_pass if orc.get(k) == "passed"]
    regress = [k for k in base_pass if orc.get(k) != "passed"]
    if not f2p or stuck or regress:
        raise SystemExit(f"{draft_id}: invalid draft (f2p={len(f2p)}, feature-not-passing={stuck[:5]}, "
                         f"regressions={regress[:5]})")
    out = C.TASKS / draft_id
    if out.exists():
        shutil.rmtree(out)
    for d in ("environment", "solution", "tests/feature"):
        (out / d).mkdir(parents=True)
    w = lambda p, s: (out / p).write_text(s, newline="\n")
    w("task.toml", task_toml(meta))
    w("instruction.md", (draft / "instruction.md").read_text())
    df = (dockerx.TEMPLATES / "Dockerfile").read_text()
    w("environment/Dockerfile", df.replace("__REPO_URL__", C.REPO_URL).replace("__BASE_COMMIT__", C.BASE_COMMIT))
    shutil.copy(draft / "solution.patch", out / "solution/solution.patch")
    w("solution/solve.sh", (dockerx.TEMPLATES / "solve.sh").read_text())
    for name in ("test.sh", "grade.py", "outcomes_plugin.py"):
        w("tests/" + name, (dockerx.TEMPLATES / name).read_text().replace("__BASE_COMMIT__", C.BASE_COMMIT))
    for f in feat.glob("*.py"):
        shutil.copy(f, out / "tests/feature" / f.name)
    w("tests/fail_to_pass.json", json.dumps(f2p, indent=1))
    w("tests/pass_to_pass.json", json.dumps(p2p, indent=0))
    print(f"rendered {out}  f2p={len(f2p)} p2p={len(p2p)}")
    return out
