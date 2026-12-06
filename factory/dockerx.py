"""Thin docker helpers: build the baseline image, run pytest in it, collect outcomes."""
import json
import subprocess
import tempfile
from pathlib import Path

from . import config as C

TEMPLATES = Path(__file__).parent / "templates"


def sh(*args, **kw):
    return subprocess.run(list(map(str, args)), capture_output=True, text=True, **kw)


def ensure_image():
    if sh("docker", "image", "inspect", C.IMAGE).returncode == 0:
        return
    ctx = Path(tempfile.mkdtemp(prefix="click-ctx-"))
    text = (TEMPLATES / "Dockerfile").read_text()
    text = text.replace("__REPO_URL__", C.REPO_URL).replace("__BASE_COMMIT__", C.BASE_COMMIT)
    (ctx / "Dockerfile").write_text(text, newline="\n")
    r = sh("docker", "build", "-q", "-t", C.IMAGE, ctx)
    if r.returncode:
        raise SystemExit("docker build failed:\n" + r.stderr)


def run_pytest(patch: Path | None = None, feature_dir: Path | None = None, extra_patches=(),
               pytest_args=("tests",), timeout=900):
    """Run pytest in a fresh container at the baseline commit; return {nodeid: outcome}."""
    ensure_image()
    work = Path(tempfile.mkdtemp(prefix="click-run-"))
    cmd = ["docker", "run", "--rm", "-v", f"{work}:/out", "-v", f"{TEMPLATES}:/plug:ro"]
    script = ["cd /app"]
    n = 0
    for p in ([patch] if patch else []) + list(extra_patches):
        cmd += ["-v", f"{Path(p).resolve()}:/patches/{n}.patch:ro"]
        script.append(f"git apply --whitespace=nowarn /patches/{n}.patch")
        n += 1
    if feature_dir:
        cmd += ["-v", f"{Path(feature_dir).resolve()}:/feat:ro"]
        script.append("mkdir -p tests/_feature && cp /feat/*.py tests/_feature/")
    script.append("OUTCOMES_FILE=/out/o.json PYTHONPATH=/plug pytest -q -p outcomes_plugin "
                  "-p no:cacheprovider " + " ".join(pytest_args) + " > /out/log.txt 2>&1; true")
    cmd += [C.IMAGE, "bash", "-c", "; ".join(script)]
    r = sh(*cmd, timeout=timeout)
    if r.returncode:
        raise RuntimeError(r.stderr)
    o = work / "o.json"
    return json.loads(o.read_text()) if o.exists() else {}
