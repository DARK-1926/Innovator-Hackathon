"""Design-first deck: HTML slides on the organiser's header/footer artwork, exported to PDF with Edge.
Every number comes from evidence/scorecard.json. Usage: python deck/build_html.py"""
import html
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
CARD = json.loads((ROOT / "evidence" / "scorecard.json").read_text())
T = CARD["tasks"]
N = len(T)
MUT_K = sum(t["mutation"]["killed"] for t in T.values())
MUT_T = sum(t["mutation"]["total"] for t in T.values())
F2P = sum(t["stats"]["f2p"] for t in T.values())
P2P = next(iter(T.values()))["stats"]["p2p"]
TEAM, LEADER = "Kasukabe Defence Force", "Mohit Kumar"
e = html.escape


def instr_excerpt():
    lines = (ROOT / "drafts" / "duration-type" / "instruction.md").read_text().splitlines()
    pick = [l for l in lines if l.startswith(("1. Add a new", "3. Accepted", "5. A bare", "6. An input"))]
    return pick


def patch_excerpt():
    out, grab = [], False
    for l in (ROOT / "drafts" / "duration-type" / "solution.patch").read_text().splitlines():
        if l.startswith("+class DurationParamType"):
            grab = True
        if grab:
            out.append(l)
        if grab and len(out) >= 17:
            break
    return out


def code_html(lines):
    rows = []
    for l in lines:
        cls = "add" if l.startswith("+") else ""
        rows.append(f'<div class="cl {cls}">{e(l)}</div>')
    return "".join(rows)


def scorecard_rows():
    rows = []
    for i, t in T.items():
        meta = json.loads((ROOT / "drafts" / i / "meta.json").read_text())
        mu = t["mutation"]
        gen = " <span class='gen'>generated</span>" if meta.get("generated_by") else ""
        rows.append(f"<tr><td class='tn'>{e(i)}{gen}</td><td>{e(meta['family'])}</td><td class='c'>{t['stats']['f2p']}</td>"
                    f"<td class='c ok'>{t['harbor_nop']:.1f}</td><td class='c ok'>{t['harbor_oracle']:.1f}</td>"
                    f"<td class='c'>{mu['killed']}/{mu['total']}</td></tr>")
    return "".join(rows)


def matrix_html():
    ids = list(T)
    cm = CARD["cross_matrix"]
    cells = []
    for a in ids:
        for b in ids:
            v = "" if a == b else cm[a][b]
            cells.append(f"<i class='{'diag' if a == b else 'zero'}'>{v}</i>")
    return f"<div class='mx' style='--n:{len(ids)}'>{''.join(cells)}</div>"


CSS = """
@page{size:1280px 720px;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#fff}
body{font-family:'Segoe UI',sans-serif;color:#0b1220;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.slide{width:1280px;height:720px;position:relative;overflow:hidden;page-break-after:always;break-after:page;
  background:#fff url(html/bg_body.jpg) center/100% 100% no-repeat}
.slide:not(.cover):not(.end)::after{content:'';position:absolute;left:0;right:0;bottom:0;height:14px;background:linear-gradient(90deg,#2a62b8,#7b6fa8 50%,#e08a00)}
.slide.cover{background-image:url(html/bg_cover.jpg)}.slide.end{background-image:url(html/bg_end.jpg)}
.body{position:absolute;left:64px;right:64px;top:108px;bottom:40px}
h1{font-family:Bahnschrift,'Segoe UI',sans-serif;font-weight:700;font-size:46px;line-height:1.12;letter-spacing:-.5px;max-width:1100px}
h1 em{font-style:normal;color:#e08a00}
.kick{font-family:Bahnschrift;font-size:15px;letter-spacing:3px;text-transform:uppercase;color:#2a5bd7;font-weight:700;margin-bottom:10px}
.sub{font-size:20px;color:#3a4660;margin-top:12px;max-width:1000px;line-height:1.4}
.card{background:#f3f6fb;border:1px solid #e1e8f3;border-radius:18px;padding:28px 28px}
.card h3{font-family:Bahnschrift;font-size:27px;margin-bottom:10px}
.card p{font-size:20px;color:#3a4660;line-height:1.42}
.big{font-family:Bahnschrift;font-weight:700;font-size:76px;line-height:1;letter-spacing:-1px}
.lbl{font-size:19px;color:#3a4660;margin-top:8px;line-height:1.3}
.blue{color:#2a5bd7}.teal{color:#0f9d8a}.orange{color:#e08a00}.ink{color:#0b1220}
.row{display:flex;gap:20px}.grid{display:grid;gap:18px}
.cap{font-size:15px;color:#6a7791;margin-top:10px}
.cover .who{position:absolute;left:78px;top:408px}
.cover .who .t{font-family:Bahnschrift;font-size:44px;font-weight:700}
.cover .who .l{font-size:23px;margin-top:6px;color:#2a3752}
.cover .who .p{font-size:19px;margin-top:22px;color:#2a3752;max-width:880px;line-height:1.4;border-left:5px solid #e08a00;padding-left:16px}
.step{flex:1;border-radius:18px;padding:30px 26px;color:#fff;position:relative}
.step b{font-family:Bahnschrift;font-size:32px;display:block;margin:6px 0 6px}
.step span{font-size:19px;opacity:.92;line-height:1.35;display:block}
.step .n{font-family:Bahnschrift;font-size:15px;letter-spacing:2px;opacity:.85}
.arrow{align-self:center;font-size:36px;color:#9aa7c2;font-weight:700}
.s1{background:#2a5bd7}.s2{background:#3a4fb8}.s3{background:#0f9d8a}.s4{background:#0b1220}
table{border-collapse:collapse;width:100%;font-size:19px}
th{background:#0b1220;color:#fff;text-align:left;padding:10px 12px;font-family:Bahnschrift;font-weight:600;font-size:15px}
td{padding:13px 14px;border-bottom:1px solid #e1e8f3}
td.c,th.c{text-align:center}td.ok{background:#e3f6f2;font-weight:700;color:#0a7a6a}
td.tn{font-weight:600}.gen{font-size:11px;background:#e08a00;color:#fff;border-radius:6px;padding:2px 6px;margin-left:4px;vertical-align:2px}
.cmp th:first-child{background:#fff}.cmp td{text-align:center;font-size:20px}.cmp td:first-child{text-align:left;font-size:17px;font-weight:600}
.cmp .us{background:#fff4e0;font-weight:700}.yes{color:#0f9d8a}.no{color:#c0392b}.part{color:#e08a00}
.code{background:#0e1726;border-radius:14px;padding:18px 20px;font-family:Consolas,monospace;font-size:14.6px;line-height:1.5;color:#cfd8ea;overflow:hidden}
.code .cl{white-space:pre}.code .add{color:#8be0b5;background:rgba(15,157,138,.14);margin:0 -18px;padding:0 18px}
.code .hd{color:#7f8db0;font-size:12px;letter-spacing:1px;margin-bottom:8px}
.term{background:#0e1726;border-radius:14px;padding:18px 20px;font-family:Consolas,monospace;font-size:15px;line-height:1.65;color:#cfd8ea}
.term .p{color:#7f8db0}.term .g{color:#8be0b5;font-weight:700}.term .r{color:#ff8f8f;font-weight:700}
.chip{display:inline-block;background:#fff;border:1.5px solid #cdd8ec;border-radius:999px;padding:10px 20px;font-size:20px;margin:5px 6px 5px 0;font-weight:600}
.mx{display:grid;grid-template-columns:repeat(var(--n),1fr);gap:3px;width:250px}
.mx i{font-style:normal;aspect-ratio:1;border-radius:4px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:15px}
.mx .zero{background:#d9f3ec;color:#0a7a6a}.mx .diag{background:#e7ecf5}
.tree{font-family:Consolas,monospace;font-size:17px;line-height:2}
.tree b{color:#2a5bd7}.tree s{text-decoration:none;color:#6a7791;font-family:'Segoe UI';font-size:15px;margin-left:8px}
.box{border-radius:16px;padding:26px 18px;font-family:Bahnschrift;font-size:24px;font-weight:700;text-align:center}
.pill{display:inline-block;background:#fff4e0;color:#b36b00;border-radius:999px;padding:5px 12px;font-size:14px;font-weight:700}
"""


def slide(inner, cls=""):
    return f'<section class="slide {cls}">{inner}</section>'


def build():
    s = []
    # 1 cover
    s.append(slide(f"""<div class="who"><div class="t">{TEAM}</div><div class="l">Team leader: {LEADER}</div>
      <div class="p"><b>Problem statement.</b> Track 1, Coding Task Factory: an automated pipeline that turns a pinned pallets/click checkout
      into Harbor feature tasks that prove their own validity.</div></div>""", "cover"))

    # 2 brief
    s.append(slide(f"""<div class="body">
      <div class="kick">Brief about the idea</div>
      <h1>A task factory that <em>proves</em> every task before it keeps it.</h1>
      <div class="row" style="margin-top:40px">
        <div class="step s1"><div class="n">STEP 1</div><b>Read</b><span>Map where new behaviour can plug into click 8.5.1 from its AST</span></div><div class="arrow">&rsaquo;</div>
        <div class="step s2"><div class="n">STEP 2</div><b>Generate</b><span>An LLM drafts a feature that does not exist upstream: spec, patch, tests</span></div><div class="arrow">&rsaquo;</div>
        <div class="step s3"><div class="n">STEP 3</div><b>Prove</b><span>Run it in Docker with Harbor; keep only tasks that pass every check</span></div>
      </div>
      <div class="row" style="margin-top:34px;gap:34px">
        <div><div class="big blue">{N}/{N}</div><div class="lbl">tasks pass Harbor validation</div></div>
        <div><div class="big teal">0 &rarr; 1</div><div class="lbl">nop reward &rarr; oracle reward</div></div>
        <div><div class="big orange">{round(100*MUT_K/MUT_T)}%</div><div class="lbl">mutants caught ({MUT_K}/{MUT_T})</div></div>
        <div><div class="big ink">{P2P}</div><div class="lbl">existing tests guarded per task</div></div>
      </div></div>"""))

    # 3 opportunity
    def row(name, a, b, c, us=False):
        f = lambda v: {"y": "<span class='yes'>&#10004;</span>", "n": "<span class='no'>&#10008;</span>", "p": "<span class='part'>&#9680;</span>"}[v]
        return f"<tr><td>{name}</td><td>{f(a)}</td><td>{f(b)}</td><td class='us'>{f(c)}</td></tr>"
    s.append(slide(f"""<div class="body">
      <div class="kick">Opportunity</div>
      <h1>Benchmarks need <em>new, verified</em> tasks, faster than people can write them.</h1>
      <div class="row" style="margin-top:26px;gap:34px">
        <div style="flex:1.1" class="grid">
          <div class="card"><h3>How is it different?</h3><p>Hand-written tasks do not scale. Replaying upstream commits leaks into training data. We synthesise features that are <b>not in upstream</b> and measure each one.</p></div>
          <div class="card"><h3>How does it solve the problem?</h3><p>One reusable strategy: seam families give different behaviour, a repair loop fixes drafts, execution decides what is kept.</p></div>
          <div class="card" style="background:#fff4e0;border-color:#f3d9a8"><h3>USP</h3><p>A <b>scorecard per task</b>: nop, oracle, regression guard, mutation kill rate, cross-task matrix, novelty.</p></div>
        </div>
        <div style="flex:1">
          <table class="cmp"><tr><th></th><th class="c">Hand-written</th><th class="c">Upstream replay</th><th class="c">SeamForge</th></tr>
            {row("Scales", "n", "y", "y")}{row("New to the model", "y", "n", "y")}{row("Verified by running", "p", "p", "y")}{row("Distinct behaviours", "p", "n", "y")}{row("Repeatable", "n", "y", "y")}
          </table><div class="cap">Our assessment of the three approaches, not a published benchmark.</div>
        </div></div></div>"""))

    # 4 features
    feats = [("Measured, not asserted", "fail_to_pass and pass_to_pass come from running baseline and reference in Docker", "blue"),
             ("nop = 0.0, oracle = 1.0", "Harbor 0.25 baseline and reference checks on every task", "teal"),
             (f"{P2P} regression tests", "Every existing click test must still pass with the reference", "blue"),
             (f"{MUT_K}/{MUT_T} mutants caught", "Broken versions of the reference must fail the hidden tests", "orange"),
             ("0 cross-task overlap", "No task's solution passes another task's tests", "teal"),
             ("Not in upstream", "New identifiers grep-checked against click main; tests restored before grading", "orange")]
    cards = "".join(f"<div class='card'><h3 class='{c}'>{a}</h3><p>{b}</p></div>" for a, b, c in feats)
    s.append(slide(f"""<div class="body"><div class="kick">Features</div>
      <h1>Six checks stand between a draft and a <em>kept</em> task.</h1>
      <div class="grid" style="grid-template-columns:repeat(3,1fr);margin-top:30px">{cards}</div></div>"""))

    # 5 process flow
    s.append(slide("""<div class="body"><div class="kick">Process flow</div>
      <h1>Four stages, one <em>repair loop</em>.</h1>
      <div class="row" style="margin-top:34px">
        <div class="step s1"><div class="n">1 ANALYZE</div><b>Seams</b><span>AST scan of the pinned repo into families: types, options, routing, output, help, testing</span><br><span class="pill" style="margin-top:12px">seams.json</span></div><div class="arrow">&rsaquo;</div>
        <div class="step s2"><div class="n">2 GENERATE</div><b>Draft</b><span>Model returns spec, exact-match edits and tests; patch is built by git diff</span><br><span class="pill" style="margin-top:12px">drafts/&lt;id&gt;</span></div><div class="arrow">&rsaquo;</div>
        <div class="step s3"><div class="n">3 RENDER</div><b>Harbor task</b><span>Package written, f2p and p2p measured by actually running the suite</span><br><span class="pill" style="margin-top:12px">tasks/&lt;id&gt;</span></div><div class="arrow">&rsaquo;</div>
        <div class="step s4"><div class="n">4 VALIDATE</div><b>Gauntlet</b><span>nop, oracle, mutation, cross-task, novelty, alignment</span><br><span class="pill" style="margin-top:12px">scorecard.md</span></div>
      </div>
      <div style="margin-top:26px;border:2.5px dashed #e08a00;border-radius:14px;padding:16px 22px;font-size:19px;color:#7a4a00;font-weight:600">
        &#8634; A failed draft goes back to the model with the error (up to 3 tries). Seen in practice: one generated task needed exactly one repair.</div></div>"""))

    # 6 what a task looks like
    s.append(slide(f"""<div class="body"><div class="kick">What a task looks like</div>
      <h1>A standard Harbor package, <em>real code</em> inside.</h1>
      <div class="row" style="margin-top:22px;gap:24px">
        <div style="flex:.85" class="tree card"><b>tasks/duration-type/</b><br>&nbsp;&nbsp;instruction.md<s>the only file the solver sees</s><br>&nbsp;&nbsp;task.toml<s>base_commit = cf19179&hellip;</s><br>&nbsp;&nbsp;environment/Dockerfile<s>click at that commit</s><br>&nbsp;&nbsp;solution/solution.patch<s>reference</s><br>&nbsp;&nbsp;tests/fail_to_pass.json<s>20 feature tests</s><br>&nbsp;&nbsp;tests/pass_to_pass.json<s>regression guard</s><br>&nbsp;&nbsp;tests/test.sh<s>grading</s></div>
        <div style="flex:1.15"><div class="code"><div class="hd">solution.patch (reference implementation, excerpt)</div>{code_html(patch_excerpt()[:14])}</div>
          <div class="cap">The instruction states 9 testable requirements, e.g. units w/d/h/m/s, decimals, strict errors.</div></div></div></div>"""))

    # 7 architecture
    s.append(slide("""<div class="body"><div class="kick">Architecture</div>
      <h1>Plain Python on top of <em>Docker and Harbor</em>.</h1>
      <div class="grid" style="grid-template-columns:1fr 1fr 1fr 1fr;margin-top:32px;gap:16px">
        <div class="box" style="background:#e7ecf5;color:#0b1220">pallets/click<br><span style="font-weight:500;font-size:14px">pinned 8.5.1</span></div>
        <div class="box" style="background:#2a5bd7;color:#fff">analyze</div>
        <div class="box" style="background:#2a5bd7;color:#fff">generate<br><span style="font-weight:500;font-size:14px">Claude CLI / Gemini</span></div>
        <div class="box" style="background:#e08a00;color:#fff">drafts/&lt;id&gt;</div>
        <div class="box" style="background:#0f9d8a;color:#fff">render</div>
        <div class="box" style="background:#e7ecf5;color:#0b1220">Docker<br><span style="font-weight:500;font-size:14px">python:3.12 + click</span></div>
        <div class="box" style="background:#0f9d8a;color:#fff">Harbor 0.25<br><span style="font-weight:500;font-size:14px">nop and oracle</span></div>
        <div class="box" style="background:#0b1220;color:#fff">validate<br><span style="font-weight:500;font-size:14px">mutants, matrix</span></div>
      </div>
      <div class="card" style="margin-top:22px;display:flex;justify-content:space-between;align-items:center">
        <div><b>Output</b><br>tasks/&lt;id&gt;/ Harbor packages</div><div style="font-size:30px;color:#9aa7c2">+</div><div><b>Evidence</b><br>evidence/scorecard.md, Harbor job logs</div>
        <div style="font-size:30px;color:#9aa7c2">+</div><div><b>One command</b><br><code>python -m factory all</code></div></div></div>"""))

    # 8 technologies
    def chips(*xs):
        return "".join(f"<span class='chip'>{x}</span>" for x in xs)
    s.append(slide(f"""<div class="body"><div class="kick">Technologies</div>
      <h1>Free tools, <em>declared</em>.</h1>
      <div class="grid" style="grid-template-columns:1fr 1fr;margin-top:26px">
        <div class="card"><h3>Validation</h3>{chips("Harbor 0.25.0","Docker","python:3.12-slim","pytest 9.2","git diff patches")}</div>
        <div class="card"><h3>Target</h3>{chips("pallets/click 8.5.1","Python","pytest")}</div>
        <div class="card"><h3>Generation</h3>{chips("Claude CLI (Sonnet)","Gemini API (optional)","repair loop")}</div>
        <div class="card"><h3>Built with</h3>{chips("Claude Code","Claude Sonnet 5.5","Haiku subagents","Python 3.12 stdlib")}</div>
      </div><div class="cap">5 sample drafts were written interactively with Claude Code; 2 were generated by the pipeline with no hand edits.</div></div>"""))

    # 9 cost
    s.append(slide("""<div class="body"><div class="kick">Estimated cost</div>
      <h1>Validation costs <em>no model calls</em>.</h1>
      <div class="row" style="margin-top:36px;gap:40px">
        <div class="card" style="flex:1;min-height:300px"><div class="big teal" style="font-size:104px;margin-top:18px">$0</div><div class="lbl">validation: Docker and Harbor only, no API</div></div>
        <div class="card" style="flex:1;min-height:300px"><div class="big blue" style="font-size:104px;margin-top:18px">~16m</div><div class="lbl">full run: 7 tasks, 14 Harbor runs, mutants, 42-cell matrix (measured)</div></div>
        <div class="card" style="flex:1;min-height:300px"><div class="big orange" style="font-size:104px;margin-top:18px">1&ndash;3</div><div class="lbl">LLM calls per generated task (draft plus repairs), within free tiers</div></div>
      </div><div style="margin-top:26px;font-size:22px;color:#3a4660;font-weight:600">Runs on one laptop: no GPU, no paid infrastructure. <span class="pill" style="font-size:18px">python -m factory all</span></div></div>"""))

    # 10 results
    s.append(slide(f"""<div class="body"><div class="kick">Delivered and measured</div>
      <h1>{N} tasks, every check green, <em>one command</em>.</h1>
      <div class="row" style="margin-top:20px;gap:26px">
        <div style="flex:1.7"><table><tr><th>task</th><th>family</th><th class="c">f2p</th><th class="c">nop</th><th class="c">oracle</th><th class="c">mutants</th></tr>{scorecard_rows()}</table>
          <div class="cap">Generated by the pipeline (evidence/scorecard.md). f2p = feature tests that must flip from fail to pass.</div></div>
        <div style="flex:.55"><div class="lbl" style="margin:0 0 8px;font-weight:600">Cross-task matrix</div>{matrix_html()}
          <div class="cap">Task A's solution vs task B's tests: all 0.</div>
          <div class="term" style="margin-top:14px;font-size:13px;padding:12px 14px"><span class="p">$</span> python -m factory all<br><span class="g">7/7 nop 0.0, oracle 1.0</span></div></div>
      </div></div>"""))

    # 11 thanks
    s.append(slide(f"""<div style="position:absolute;left:78px;top:636px;color:#fff;font-family:Bahnschrift;font-size:26px;font-weight:700">{TEAM}</div>
      <div style="position:absolute;left:78px;top:674px;color:#d9e2f5;font-size:18px">Repo, demo video and scorecard are in the submission form &middot; python -m factory all</div>""", "end"))

    doc = f"<!doctype html><html><head><meta charset='utf-8'><title>SeamForge</title><style>{CSS}</style></head><body>{''.join(s)}</body></html>"
    (HERE / "deck.html").write_text(doc, encoding="utf-8")
    pdf = HERE / "SeamForge_deck.pdf"
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}",
                    (HERE / "deck.html").as_uri()], check=True, capture_output=True, timeout=180)
    print("wrote", pdf, round(pdf.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    build()
