#!/usr/bin/env python3
"""Generate README.md and interactive docs/index.html leaderboards from data/runs/*.json."""
import json
from visuals import CSS, SECTION, JS, overview_svg
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RUNS_DIR = DATA / "runs"


def fmt_score(scores: dict, key: str, suffix: str = "") -> str:
    v = scores.get(key)
    if not v or v.get("score") is None:
        return "—"
    s = v["score"]
    if isinstance(s, float):
        txt = f"{s:.2f}{suffix}" if abs(s) < 100 and key != "aa_lcr" else f"{s:.1f}{suffix}"
    else:
        txt = f"{s}{suffix}"
    return f"**{txt}**"


def fmt_wall(scores: dict, key: str) -> str:
    v = scores.get(key)
    if not v or not v.get("wall_s"):
        return ""
    m = v["wall_s"] / 60.0
    return f" ({m:.1f}m)" if m < 120 else f" ({m/60:.2f}h)"


def load_runs() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(RUNS_DIR.glob("*.json"))]


def build_readme(runs: list[dict], hw: dict) -> str:
    now = max((r.get("date", "") for r in runs), default="unknown")
    lines = [
        "# BenchStack — HawgAuto Local AI Inference Leaderboards",
        "",
        "> **Reproducible local model + engine + accelerator benchmarks on AMD Strix Halo (`gfx1151` GPU + `XDNA2` Zero-GPU NPU) & CUDA workstations.**",
        f"> *Auto-generated from [`data/runs/`](data/runs/) · Latest run `{now}` · [Open the interactive dashboard](https://hawgauto.github.io/BenchStack/)*",
        "",
        "![BenchStack benchmark score atlas](docs/assets/score-atlas.svg)",
        "",
        "Each benchmark lists the highest score first, with the model and configuration beside each bar. No blended overall score. Missing results are omitted, not zero; concurrency, judges and scoring denominators differ.",
        "",
        "## Hardware Under Test (`hawg`)",
        "",
        f"- **Platform:** {hw['platform']}",
        f"- **CPU:** {hw['cpu']}",
        f"- **iGPU:** {hw['igpu']}",
        f"- **NPU:** {hw['npu']}",
        f"- **Memory:** {hw['memory']}",
        f"- **OS / Stack:** {hw['os']}",
        "",
        "---",
        "",
        "## Master Leaderboard — All Verified Local Model + Engine Combos",
        "",
        "| Model + Quant | Engine | Accel | Mode | RAM | ToolEval ↑ | HumanEval+ ↑ | Hermes20 ↑ | AA-Omni ↑ | AA-LCR ↑ | TB2.1 S1 ↑ | AgentPerf ↑ |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    # Stable alphabetical presentation; never imply an average across unequal suites.
    def sort_key(r):
        return (r["model_name"], r["run_id"])

    for r in sorted(runs, key=sort_key):
        sc = r.get("scores") or {}
        ram = f"{r['memory_gib']:.0f} GiB" if r.get("memory_gib") else "—"
        te = fmt_score(sc, "tooleval") + fmt_wall(sc, "tooleval")
        he = fmt_score(sc, "humaneval_plus", "%") + fmt_wall(sc, "humaneval_plus")
        h20 = fmt_score(sc, "hermes20") + fmt_wall(sc, "hermes20")
        omni = fmt_score(sc, "aa_omniscience")
        lcr = fmt_score(sc, "aa_lcr", "%")
        tb = fmt_score(sc, "tb21_s01", "%")
        if "tb21_s01" in sc and sc["tb21_s01"].get("raw"):
            tb += f" ({sc['tb21_s01']['raw']})"
        ap = fmt_score(sc, "agentperf", " t/s")
        accel = "🟢 NPU" if r.get("accelerator_class") == "npu" else "🔴 GPU"
        lines.append(
            f"| **{r['model_name']}** | {r['engine']} | {accel} | {r['concurrency_mode']} | {ram} | {te} | {he} | {h20} | {omni} | {lcr} | {tb} | {ap} |"
        )

    lines += [
        "",
        "---",
        "",
        "## Qwen4-35B-A3B Engine Showdown (NPU vs Halogen vs CiruHaloUltra)",
        "",
        "Exact same base model (`Qwen/Qwen4-35B-A3B`) evaluated with official Thinking Mode sampling (`temp=1.0, top_p=0.95, top_k=20, reasoning_effort=\"high\"`) across competing local Strix Halo engines:",
        "",
        "| Run ID | Engine & Quant | Accel | RAM | ToolEval | HumanEval+ | Hermes20 | AA-Omni (600Q) | AA-LCR (100K) | TB2.1 S1 (B=1) | Notes |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in [x for x in runs if x.get("model_family") == "Qwen4-35B-A3B"]:
        sc = r.get("scores") or {}
        ram = f"{r['memory_gib']:.0f} GiB" if r.get("memory_gib") else "—"
        tb = fmt_score(sc, "tb21_s01", "%")
        if "tb21_s01" in sc and sc["tb21_s01"].get("raw"):
            tb += f" ({sc['tb21_s01']['raw']})"
        note_short = (r.get("notes") or "")[:110] + ("…" if len(r.get("notes") or "") > 110 else "")
        lines.append(
            f"| `{r['run_id']}` | {r['engine']} · {r['quantization'][:38]} | {r['accelerator_class'].upper()} | {ram} | "
            f"{fmt_score(sc, 'tooleval')} | {fmt_score(sc, 'humaneval_plus', '%')} | {fmt_score(sc, 'hermes20')} | "
            f"{fmt_score(sc, 'aa_omniscience')} | {fmt_score(sc, 'aa_lcr', '%')} | {tb} | {note_short} |"
        )

    lines += [
        "",
        "---",
        "",
        "## Benchmark Suite Definitions",
        "",
        "| Benchmark | Metric | Description |",
        "|---|---|---|",
    ]
    bmeta = json.loads((DATA / "benchmarks.json").read_text(encoding="utf-8"))["benchmarks"]
    for b in bmeta:
        lines.append(f"| **{b['name']}** | `{b['metric']}` ({b['unit']}) | {b['description']} |")

    lines += [
        "",
        "## Updating the Leaderboards",
        "",
        "Add or update a JSON file in `data/runs/` (or run `python3 scripts/ingest_campaign.py ...`), then regenerate `README.md`, `docs/index.html`, and the README SVG atlas:",
        "",
        "```bash",
        "python3 scripts/build_leaderboards.py",
        "python3 -m unittest discover -s scripts -p 'test_*.py' -v",
        "```",
        "",
    ]
    return "\n".join(lines)


def build_html(runs: list[dict], hw: dict) -> str:
    payload = json.dumps({"hardware": hw, "runs": runs, "benchmarks": json.loads((DATA / "benchmarks.json").read_text())["benchmarks"]}).replace("<", "\\u003c")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>BenchStack — HawgAuto Local AI Leaderboards</title>
<style>
  :root {{
    --bg: #0b0f17; --card: #121826; --border: #232d42; --text: #e6edf7;
    --muted: #8b9bb4; --accent: #58a6ff; --npu: #3fb950; --gpu: #f78166; --gold: #e3b341;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: Inter, ui-sans-serif, system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); }}
  .wrap {{ max-width: 1400px; margin: 0 auto; padding: 28px 20px 60px; }}
  header {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 16px; border-bottom: 1px solid var(--border); padding-bottom: 18px; margin-bottom: 22px; }}
  h1 {{ margin: 0; font-size: 28px; letter-spacing: -0.02em; }}
  .sub {{ color: var(--muted); font-size: 14px; margin-top: 6px; }}
  .hw-pill {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 10px 14px; font-size: 12px; color: var(--muted); line-height: 1.5; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 18px; align-items: center; }}
  button, select, input {{ background: var(--card); color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 8px 12px; font-size: 13px; cursor: pointer; }}
  button.active {{ border-color: var(--accent); background: #19263d; color: #fff; }}
  .table-wrap {{ overflow-x: auto; background: var(--card); border: 1px solid var(--border); border-radius: 12px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ padding: 11px 12px; text-align: left; border-bottom: 1px solid var(--border); white-space: nowrap; }}
  th {{ color: var(--muted); font-weight: 600; cursor: pointer; user-select: none; background: #0f1522; position: sticky; top: 0; }}
  th:hover {{ color: var(--text); }}
  td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  tr:hover td {{ background: rgba(88, 166, 255, 0.05); }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 600; }}
  .badge.npu {{ background: rgba(63, 185, 80, 0.16); color: var(--npu); border: 1px solid rgba(63, 185, 80, 0.35); }}
  .badge.gpu {{ background: rgba(247, 129, 102, 0.16); color: var(--gpu); border: 1px solid rgba(247, 129, 102, 0.35); }}
  .best {{ color: var(--gold); font-weight: 700; }}
  .subval {{ display: block; font-size: 11px; color: var(--muted); font-weight: 400; }}
  .notes-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 14px; margin-top: 22px; }}
  .note-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px; font-size: 12.5px; line-height: 1.5; }}
  .note-card h3 {{ margin: 0 0 6px; font-size: 14px; color: var(--accent); }}
  .note-meta {{ color: var(--muted); font-size: 11.5px; margin-bottom: 6px; }}
{CSS}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>BenchStack</h1>
      <div class="sub">Local AI Inference Leaderboards &amp; Reproducible Benchmark Repository · AMD Strix Halo GPU &amp; Zero-GPU XDNA2 NPU</div>
    </div>
    <div class="hw-pill" id="hwBox"></div>
  </header>

  <div class="controls">
    <button class="active" data-filter="all">All Runs</button>
    <button data-filter="Qwen4-35B-A3B">Qwen4-35B-A3B</button>
    <button data-filter="npu">Zero-GPU NPU Only</button>
    <button data-filter="gpu">GPU Only</button>
    <button data-filter="b1">Clean B=1 Solo</button>
    <input id="searchBox" type="search" placeholder="Filter model / engine..." style="margin-left:auto; min-width:220px; cursor:text;" />
  </div>

{SECTION}
  <div class="table-wrap">
    <table id="lbTable">
      <thead>
        <tr>
          <th data-sort="model_name">Model + Quant</th>
          <th data-sort="engine">Engine</th>
          <th data-sort="accelerator_class">Accel</th>
          <th data-sort="concurrency_mode">Mode</th>
          <th class="num" data-sort="memory_gib">RAM</th>
          <th class="num" data-sort="tooleval">ToolEval ↑</th>
          <th class="num" data-sort="humaneval_plus">HumanEval+ ↑</th>
          <th class="num" data-sort="hermes20">Hermes20 ↑</th>
          <th class="num" data-sort="aa_omniscience">AA-Omni ↑</th>
          <th class="num" data-sort="aa_lcr">AA-LCR ↑</th>
          <th class="num" data-sort="tb21_s01">TB2.1 S1 ↑</th>
          <th class="num" data-sort="agentperf">AgentPerf ↑</th>
        </tr>
      </thead>
      <tbody></tbody>
    </table>
  </div>

  <div class="notes-grid" id="notesGrid"></div>
</div>
<script>
const DATA = {payload};
document.getElementById('hwBox').innerHTML =
  `<strong>${{DATA.hardware.platform}}</strong><br>${{DATA.hardware.cpu}}<br>${{DATA.hardware.igpu}} · ${{DATA.hardware.npu}}`;

let curFilter = 'all';
let sortKey = 'hermes20';
let sortAsc = false;
const METRICS = ['tooleval','humaneval_plus','hermes20','aa_omniscience','aa_lcr','tb21_s01','agentperf'];
{JS}

function valOf(r, k) {{
  if (METRICS.includes(k)) return r.scores?.[k]?.score ?? null;
  return r[k] ?? null;
}}

function render() {{
  const q = document.getElementById('searchBox').value.trim().toLowerCase();
  let rows = DATA.runs.filter(r => {{
    if (curFilter === 'Qwen4-35B-A3B' && r.model_family !== 'Qwen4-35B-A3B') return false;
    if (curFilter === 'npu' && r.accelerator_class !== 'npu') return false;
    if (curFilter === 'gpu' && r.accelerator_class !== 'gpu') return false;
    if (curFilter === 'b1' && !String(r.concurrency_mode || '').includes('B=1 Solo')) return false;
    if (q && !`${{r.model_name}} ${{r.engine}} ${{r.quantization}} ${{r.run_id}}`.toLowerCase().includes(q)) return false;
    return true;
  }});

  renderCharts(rows);
  const best = {{}};
  for (const m of METRICS) {{
    const vals = rows.map(r => valOf(r, m)).filter(v => v !== null);
    if (vals.length) best[m] = Math.max(...vals);
  }}

  rows.sort((a, b) => {{
    const va = valOf(a, sortKey), vb = valOf(b, sortKey);
    if (va === null && vb === null) return 0;
    if (va === null) return 1;
    if (vb === null) return -1;
    if (typeof va === 'string') return sortAsc ? va.localeCompare(vb) : vb.localeCompare(va);
    return sortAsc ? va - vb : vb - va;
  }});

  const cell = (r, m, suf='') => {{
    const obj = r.scores?.[m];
    if (!obj || obj.score == null) return '<td class="num">—</td>';
    const isBest = best[m] !== undefined && obj.score === best[m] && rows.length > 1;
    const sub = obj.raw ? obj.raw : (obj.wall_s ? `${{(obj.wall_s/60).toFixed(1)}}m` : '');
    const wall = (obj.raw && obj.wall_s) ? ` · ${{(obj.wall_s/60).toFixed(1)}}m` : '';
    return `<td class="num ${{isBest ? 'best' : ''}}">${{obj.score}}${{suf}}${{sub ? `<span class="subval">${{esc(sub)}}${{esc(wall)}}</span>` : ''}}</td>`;
  }};

  document.querySelector('#lbTable tbody').innerHTML = rows.map(r => `
    <tr>
      <td><strong>${{esc(r.model_name)}}</strong><span class="subval">${{esc(r.quantization)}}</span></td>
      <td>${{esc(r.engine)}}<span class="subval">${{esc(r.date)}} · ${{esc(r.status)}}</span></td>
      <td><span class="badge ${{r.accelerator_class}}">${{r.accelerator_class.toUpperCase()}}</span></td>
      <td>${{esc(r.concurrency_mode)}}</td>
      <td class="num">${{r.memory_gib ? r.memory_gib.toFixed(0)+' GiB' : '—'}}</td>
      ${{cell(r,'tooleval')}}
      ${{cell(r,'humaneval_plus','%')}}
      ${{cell(r,'hermes20')}}
      ${{cell(r,'aa_omniscience')}}
      ${{cell(r,'aa_lcr','%')}}
      ${{cell(r,'tb21_s01','%')}}
      ${{cell(r,'agentperf',' t/s')}}
    </tr>
  `).join('');

  document.getElementById('notesGrid').innerHTML = rows.map(r => `
    <div class="note-card">
      <h3>${{esc(r.model_name)}} — ${{esc(r.engine)}}</h3>
      <div class="note-meta">${{esc(r.run_id)}} · ${{esc(r.sampling)}}</div>
      <div>${{esc(r.notes || '')}}</div>
    </div>
  `).join('');
}}

document.querySelectorAll('.controls button').forEach(btn => btn.onclick = () => {{
  document.querySelectorAll('.controls button').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  curFilter = btn.dataset.filter;
  render();
}});
document.getElementById('searchBox').oninput = render;
document.querySelectorAll('th[data-sort]').forEach(th => th.onclick = () => {{
  const k = th.dataset.sort;
  if (sortKey === k) sortAsc = !sortAsc; else {{ sortKey = k; sortAsc = false; }}
  render();
}});
render();
</script>
</body>
</html>
"""


def main():
    hw = json.loads((DATA / "hardware.json").read_text(encoding="utf-8"))
    runs = load_runs()
    assets = ROOT / "docs" / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    (assets / "score-atlas.svg").write_text(overview_svg(runs), encoding="utf-8")
    (ROOT / "README.md").write_text(build_readme(runs, hw), encoding="utf-8")
    (ROOT / "docs" / "index.html").write_text(build_html(runs, hw), encoding="utf-8")
    print(f"Built README.md and docs/index.html from {len(runs)} runs cleanly.")


if __name__ == "__main__":
    main()
