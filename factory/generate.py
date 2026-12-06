"""Stage 2: LLM-driven task generation with a validate-and-repair loop.

contract the model must return (JSON):
  {"id": "kebab-id", "title": "...", "difficulty": "easy|medium|hard",
   "novelty_symbols": ["unique_new_identifier", ...],
   "instruction_md": "...",                       # numbered, testable requirements
   "edits": [{"file": "src/click/x.py", "old": "exact unique snippet", "new": "replacement"}],
   "test_py": "full pytest file (imports click + click.testing only)"}
The pipeline turns `edits` into a reference patch with `git diff` (so patches are always well-formed),
renders the Harbor package and executes baseline + reference in Docker. Failures are fed back to the
model for repair (max 3 attempts). Backends: gemini (GEMINI_API_KEY), claude (claude CLI headless)."""
import json
import os
import re
import subprocess
import urllib.request

from . import analyze, render
from . import config as C

CLONE = analyze.CLONE

RULES = """You are a senior engineer writing ONE new feature-development task for evaluating AI coding systems.
Repository: pallets/click at tag 8.5.1 (Python, pytest). The feature MUST be new behaviour that does not
exist in click (any release) and must not be a bug fix. Family: {family}. Existing tasks (do NOT overlap
in behaviour): {taken}.
Requirements:
- instruction_md: a title, a short motivation, then a numbered list of precise, testable requirements
  (names, signatures, messages, edge cases). A solver sees ONLY this file, so everything the tests check
  must be derivable from it. End with: "Existing behaviour must not change."
- edits: minimal, idiomatic changes to src/click/*.py (plus export in __init__.py if public). Each `old` must
  match exactly once in the file. Keep type hints and style consistent with the surrounding code.
- test_py: 8-15 focused pytest tests, no network, no files outside tmp, deterministic, using only click and
  click.testing. They must fail on the unmodified repo and pass with your edits. Test behaviour, not wording
  outside what instruction_md specifies.
- novelty_symbols: 1-3 identifiers that would appear in the source only because of your feature.
Respond with a single JSON object, no prose.

Relevant source (truncated):
```python
{source}
```
"""


def call_llm(prompt):
    backend = os.environ.get("FACTORY_BACKEND") or ("gemini" if os.environ.get("GEMINI_API_KEY") else "claude")
    if backend == "gemini":
        model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
        req = urllib.request.Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            data=json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                             "generationConfig": {"responseMimeType": "application/json", "temperature": 0.7}}).encode(),
            headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.load(r)["candidates"][0]["content"]["parts"][0]["text"]
    out = subprocess.run(["claude", "-p", "--model", os.environ.get("CLAUDE_MODEL", "sonnet")], input=prompt,
                         capture_output=True, text=True, timeout=900, encoding="utf-8")
    if out.returncode:
        raise RuntimeError(out.stderr)
    return out.stdout


def parse_json(text):
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0))


def apply_edits(edits):
    subprocess.run(["git", "-C", CLONE, "checkout", "-q", "--", "."], check=True)
    for e in edits:
        p = CLONE / e["file"]
        s = p.read_bytes().decode()
        if s.count(e["old"]) != 1:
            raise ValueError(f"edit target must match exactly once in {e['file']} (found {s.count(e['old'])}): {e['old'][:80]!r}")
        p.write_bytes(s.replace(e["old"], e["new"]).encode())
    patch = subprocess.run(["git", "-C", CLONE, "diff"], capture_output=True, text=True, encoding="utf-8").stdout
    subprocess.run(["git", "-C", CLONE, "checkout", "-q", "--", "."], check=True)
    return patch


def write_draft(spec, patch):
    d = C.DRAFTS / spec["id"]
    (d / "tests").mkdir(parents=True, exist_ok=True)
    (d / "instruction.md").write_text(spec["instruction_md"], newline="\n")
    (d / "solution.patch").write_text(patch, newline="\n")
    (d / "tests" / "test_feature.py").write_text(spec["test_py"], newline="\n")
    meta = {"id": spec["id"], "title": spec["title"], "family": spec["family"], "difficulty": spec.get("difficulty", "medium"),
            "feature_files": ["tests/test_feature.py"], "novelty_symbols": spec["novelty_symbols"],
            "generated_by": os.environ.get("FACTORY_BACKEND", "auto")}
    (d / "meta.json").write_text(json.dumps(meta), newline="\n")


def generate(family, attempts=3):
    analyze.bootstrap()
    taken = [p.name for p in C.DRAFTS.iterdir() if (p / "meta.json").exists()]
    prompt = RULES.format(family=family, taken=", ".join(taken) or "none", source=analyze.source_excerpt(family))
    feedback = ""
    for n in range(1, attempts + 1):
        try:
            raw = call_llm(prompt + feedback)
            (C.EVIDENCE / "generate-last-response.txt").write_text(raw, encoding="utf-8")
            spec = parse_json(raw)
            spec["family"] = family
            spec["id"] = re.sub(r"-+", "-", re.sub(r"[^a-z0-9-]", "-", (spec.get("id") or spec["title"]).lower())).strip("-")[:40]
            patch = apply_edits(spec["edits"])
            write_draft(spec, patch)
            render.render(spec["id"])
            print(f"generated {spec['id']} on attempt {n}")
            return spec["id"]
        except (SystemExit, Exception) as e:  # feed the failure back to the model (KeyError etc. included)
            feedback = f"\n\nYour previous attempt failed validation: {type(e).__name__}: {e}\nReturn ONLY one JSON object with keys id, title, difficulty, novelty_symbols, instruction_md, edits, test_py. Fix it."
            print(f"attempt {n} failed: {str(e)[:300]}")
    raise SystemExit(f"could not generate a valid {family} task in {attempts} attempts")
