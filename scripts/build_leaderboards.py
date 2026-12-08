#!/usr/bin/env python3
"""Generate README.md and interactive docs/index.html leaderboards from data/runs/*.json."""
import hashlib
import json
from visuals import CSS, SECTION, JS, ledger_svg, model_size_rank, nothink_he_svg, overview_svg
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


def build_readme(runs: list[dict], hw: dict, svg_hash: str = "", ledger_hash: str = "", nothink_hash: str = "") -> str:
    now = max((r.get("date", "") for r in runs), default="unknown")
    lines = [
        "# BenchStack — HawgAuto Local AI Inference Leaderboards",
        "",
        "> **Reproducible local model + engine + accelerator benchmarks on AMD Strix Halo (`gfx1151` GPU + `XDNA2` Zero-GPU NPU) & CUDA workstations.**",
        f"> *Auto-generated from [`data/runs/`](data/runs/) · Latest run `{now}` · [Open the interactive dashboard](https://hawgauto.github.io/BenchStack/)*",
        "",
        f"![BenchStack Full Ledger](docs/assets/full-ledger.svg?v={ledger_hash})" if ledger_hash else "![BenchStack Full Ledger](docs/assets/full-ledger.svg)",
        "",
        "## Full Ledger — All Verified Local Model + Engine Combos",
        "",
        "Matches the **Full Ledger** view on the [interactive dashboard](https://hawgauto.github.io/BenchStack/) — `★` marks the highest displayed score in each column (not a matched-condition winner; Model Mem = model + resident PLE weights only, excluding KV & PLE caches).",
        "",
        "| Model + Quant | Engine | Accel | Mode | Model Mem | ToolEval ↑ | HumanEval+ ↑ | Hermes20 ↑ | AA-Omni ↑ | AA-LCR ↑ | TB2.1 S1 ↑ | AgentPerf ↑ |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    metrics_list = ["tooleval", "humaneval_plus", "hermes20", "aa_omniscience", "aa_lcr", "tb21_s01", "agentperf"]
    best_by_metric = {}
    for m in metrics_list:
        vals = [r.get("scores", {}).get(m, {}).get("score") for r in runs]
        vals = [v for v in vals if v is not None]
        if vals:
            best_by_metric[m] = max(vals)

    def ledger_cell(sc, m, suf=""):
        obj = sc.get(m)
        if not obj or obj.get("score") is None:
            return "—"
        val = obj["score"]
        is_best = best_by_metric.get(m) == val and len(runs) > 1
        top = f"★ **{val:g}{suf}**" if is_best else f"**{val:g}{suf}**"
        sub_parts = []
        if m == "aa_omniscience":
            if obj.get("accuracy_pct") is not None and obj.get("hallucination_pct") is not None:
                sub_parts.append(f"{obj['accuracy_pct']:g}% acc / {obj['hallucination_pct']:g}% hall")
        elif obj.get("raw"):
            sub_parts.append(str(obj["raw"]))
        if obj.get("wall_s"):
            sub_parts.append(f"{obj['wall_s']/60.0:.1f}m")
        sub = f"<br><sub>{' · '.join(sub_parts)}</sub>" if sub_parts else ""
        return top + sub

    sort_key = model_size_rank

    for r in sorted(runs, key=sort_key):
        sc = r.get("scores") or {}
        ram = f"{r['memory_gib']:g} GiB" if r.get("memory_gib") is not None else "—"
        accel = "🟢 NPU" if r.get("accelerator_class") == "npu" else "🔴 GPU"
        model_col = f"**{r['model_name']}**<br><sub>{r.get('quantization', '')}</sub>"
        engine_col = f"{r['engine']}<br><sub>{r.get('date', '')} · {r.get('status', '')}</sub>"
        lines.append(
            f"| {model_col} | {engine_col} | {accel} | {r['concurrency_mode']} | {ram} | "
            f"{ledger_cell(sc, 'tooleval')} | {ledger_cell(sc, 'humaneval_plus', '%')} | "
            f"{ledger_cell(sc, 'hermes20')} | {ledger_cell(sc, 'aa_omniscience')} | "
            f"{ledger_cell(sc, 'aa_lcr', '%')} | {ledger_cell(sc, 'tb21_s01', '%')} | "
            f"{ledger_cell(sc, 'agentperf', ' t/s')} |"
        )

    lines += [
        "",
        "---",
        "",
        "<details>",
        "<summary><strong>View Ranked Bar-Chart Score Atlas (per-suite charts)</strong></summary>",
        "",
        f"![BenchStack benchmark score atlas](docs/assets/score-atlas.svg?v={svg_hash})" if svg_hash else "![BenchStack benchmark score atlas](docs/assets/score-atlas.svg)",
        "",
        "Each benchmark lists the highest score first, with the model and configuration beside each bar. No blended overall score. Missing results are omitted, not zero; concurrency, judges and scoring denominators differ.",
        "",
        "</details>",
        "",
        "---",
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
        "## Qwen4-35B-A3B Engine Showdown (NPU vs Halogen vs CiruHaloUltra vs Atlas NVFP4)",
        "",
        "Exact same base model (`Qwen/Qwen4-35B-A3B`) evaluated with official Thinking Mode sampling (`temp=1.0, top_p=0.95, top_k=20, reasoning_effort=\"high\"`) across competing local Strix Halo engines:",
        "",
        "| Run ID | Engine & Quant | Accel | Model Mem | ToolEval | HumanEval+ | Hermes20 | AA-Omni (600Q) | AA-LCR (100K) | TB2.1 S1 (B=1) | AgentPerf (B=1) | Notes |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in [x for x in sorted(runs, key=sort_key) if x.get("model_family") == "Qwen4-35B-A3B"]:
        sc = r.get("scores") or {}
        ram = f"{r['memory_gib']:g} GiB" if r.get("memory_gib") is not None else "—"
        tb = fmt_score(sc, "tb21_s01", "%")
        if "tb21_s01" in sc and sc["tb21_s01"].get("raw"):
            tb += f" ({sc['tb21_s01']['raw']})"
        ap = fmt_score(sc, "agentperf", " t/s")
        note_short = (r.get("notes") or "")[:110] + ("…" if len(r.get("notes") or "") > 110 else "")
        lines.append(
            f"| `{r['run_id']}` | {r['engine']} · {r['quantization'][:40]} | {r['accelerator_class'].upper()} | {ram} | "
            f"{fmt_score(sc, 'tooleval')} | {fmt_score(sc, 'humaneval_plus', '%')} | {fmt_score(sc, 'hermes20')} | "
            f"{fmt_score(sc, 'aa_omniscience')} | {fmt_score(sc, 'aa_lcr', '%')} | {tb} | {ap} | {note_short} |"
        )

    nt_runs = [r for r in runs if (r.get("ablations") or {}).get("humaneval_plus_nothink", {}).get("score") is not None]
    if nt_runs:
        nt_runs.sort(key=lambda r: (
            -float(r["ablations"]["humaneval_plus_nothink"]["score"]),
            float(r["ablations"]["humaneval_plus_nothink"].get("wall_s") or 1e9),
            r["model_name"],
        ))
        nt_img = f"![HumanEval+ 164 Thinking-OFF Parity](docs/assets/nothink-humaneval.svg?v={nothink_hash})" if nothink_hash else "![HumanEval+ 164 Thinking-OFF Parity](docs/assets/nothink-humaneval.svg)"
        lines += [
            "",
            "---",
            "",
            "## Thinking-OFF vs. Thinking-ON `HumanEval+ 164` Parity (`temp=0.7, top_p=0.8, top_k=20, pp=1.5`)",
            "",
            "Matched non-thinking Qwen4 Instruct sampling (`thinking=OFF, temp=0.7, top_p=0.8, top_k=20, presence_penalty=1.5`, Clean `B=1` Solo) tracked separately from the official Thinking-ON ledger above:",
            "",
            nt_img,
            "",
            "| Model + Engine | Accel | Model Mem | Thinking-OFF ↑ | Off Time | Out Tok | Thinking-ON | On Time | Δ Score | Speedup |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for r in nt_runs:
            nt = r["ablations"]["humaneval_plus_nothink"]
            on = (r.get("scores") or {}).get("humaneval_plus") or {}
            ram = f"{r['memory_gib']:g} GiB" if r.get("memory_gib") is not None else "—"
            nt_m = f"{nt['wall_s']/60.0:.1f}m" if nt.get("wall_s") else "—"
            on_m = f"{on['wall_s']/60.0:.1f}m" if on.get("wall_s") else "—"
            on_str = f"{on['score']:.2f}% ({on.get('raw', '')})" if on.get("score") is not None else "—"
            d_str = f"{nt['score'] - on['score']:+.2f}%" if on.get("score") is not None else "—"
            sp_str = f"**{on['wall_s']/nt['wall_s']:.1f}×**" if (nt.get("wall_s") and on.get("wall_s")) else "—"
            lines.append(
                f"| **{r['model_name']}**<br><sub>{r['engine']}</sub> | {r['accelerator_class'].upper()} | {ram} | "
                f"**{nt['score']:.2f}%** ({nt.get('raw', '')}) | {nt_m} | {nt.get('out_tokens', 0):,} | "
                f"{on_str} | {on_m} | {d_str} | {sp_str} |"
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
      <thead></thead>
      <tbody></tbody>
    </table>
  </div>

  <div id="nothinkSection" style="display:none; margin-top:28px;">
    <div class="section-head" style="margin-top:0">
      <div>
        <h2>Thinking-OFF vs. Thinking-ON HumanEval+ 164 Parity</h2>
        <div class="chart-copy" style="margin-bottom:0">Matched non-thinking Qwen4 Instruct profile (<code>thinking=OFF, temp=0.7, top_p=0.8, top_k=20, presence_penalty=1.5</code>, Clean B=1 Solo) — tracked separately from the official Thinking-ON Full Ledger.</div>
      </div>
    </div>
    <div class="table-wrap">
      <table id="nothinkTable">
        <thead>
          <tr>
            <th>Model + Engine</th>
            <th>Accel</th>
            <th class="num">Model Mem</th>
            <th class="num">Thinking-OFF ↑</th>
            <th class="num">Off Wall ↓</th>
            <th class="num">Out Tokens</th>
            <th class="num">Thinking-ON</th>
            <th class="num">On Wall</th>
            <th class="num">Δ Score</th>
            <th class="num">Speedup ↑</th>
          </tr>
        </thead>
        <tbody></tbody>
      </table>
    </div>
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

function bindSortHeaders() {{
  document.querySelectorAll('th[data-sort]').forEach(th => th.onclick = () => {{
    const k = th.dataset.sort;
    if (sortKey === k) sortAsc = !sortAsc; else {{ sortKey = k; sortAsc = false; }}
    render();
  }});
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
  renderInteractiveTable(rows);

  const ntSec = document.getElementById('nothinkSection');
  const ntBody = document.querySelector('#nothinkTable tbody');
  const ntRows = rows.filter(r => r.ablations?.humaneval_plus_nothink?.score != null)
    .sort((a, b) => (b.ablations.humaneval_plus_nothink.score - a.ablations.humaneval_plus_nothink.score)
      || ((a.ablations.humaneval_plus_nothink.wall_s || 1e9) - (b.ablations.humaneval_plus_nothink.wall_s || 1e9)));
  if (ntSec && ntBody) {{
    if (ntRows.length) {{
      const bestNt = Math.max(...ntRows.map(r => r.ablations.humaneval_plus_nothink.score));
      if (ntSec.style) ntSec.style.display = 'block';
      ntBody.innerHTML = ntRows.map(r => {{
        const nt = r.ablations.humaneval_plus_nothink;
        const on = r.scores?.humaneval_plus;
        const isBest = nt.score === bestNt && ntRows.length > 1;
        const delta = on?.score != null ? (nt.score - on.score) : null;
        const speedup = (nt.wall_s && on?.wall_s) ? (on.wall_s / nt.wall_s) : null;
        return `<tr>
          <td><strong>${{esc(r.model_name)}}</strong><span class="subval">${{esc(r.engine)}}</span></td>
          <td><span class="badge ${{r.accelerator_class}}">${{r.accelerator_class.toUpperCase()}}</span></td>
          <td class="num">${{esc(fmtMem(r.memory_gib))}}</td>
          <td class="num ${{isBest ? 'best' : ''}}">${{nt.score.toFixed(2)}}%<span class="subval">${{esc(nt.raw || '')}}</span></td>
          <td class="num">${{nt.wall_s ? (nt.wall_s/60).toFixed(1) + 'm' : '—'}}</td>
          <td class="num">${{nt.out_tokens != null ? nt.out_tokens.toLocaleString() : '—'}}</td>
          <td class="num">${{on?.score != null ? on.score.toFixed(2) + '%' : '—'}}<span class="subval">${{esc(on?.raw || '')}}</span></td>
          <td class="num">${{on?.wall_s ? (on.wall_s/60).toFixed(1) + 'm' : '—'}}</td>
          <td class="num">${{delta != null ? (delta >= 0 ? '+' : '') + delta.toFixed(2) + '%' : '—'}}</td>
          <td class="num" style="color:var(--npu);font-weight:700">${{speedup != null ? speedup.toFixed(1) + '×' : '—'}}</td>
        </tr>`;
      }}).join('');
    }} else {{
      if (ntSec.style) ntSec.style.display = 'none';
    }}
  }}

  document.getElementById('notesGrid').innerHTML = rows.map(r => {{
    const corr = r.scores?.tb21_s01?.correction;
    const corrTag = corr ? `<div class="correction-box" style="margin-top:8px"><strong>TB2.1 Correction (${{esc(corr.date)}}):</strong> ${{esc(corr.recorded_raw)}} → ${{esc(r.scores.tb21_s01.raw)}} on <code>${{esc(corr.task)}}</code> · evidence: <code>${{esc(corr.evidence)}}</code></div>` : '';
    const heCorr = r.scores?.humaneval_plus?.correction;
    const heCorrTag = heCorr ? `<div class="correction-box" style="margin-top:8px"><strong>HumanEval+ Correction (${{esc(heCorr.date)}}):</strong> ${{esc(heCorr.recorded_raw)}} → ${{esc(r.scores.humaneval_plus.raw)}} (+${{esc(heCorr.recovered_count)}} unclosed-fence SyntaxError recoveries) · evidence: <code>${{esc(heCorr.evidence)}}</code></div>` : '';
    return `
      <div class="note-card">
        <h3>${{esc(labelOf(r))}} — ${{esc(r.engine)}}</h3>
        <div class="note-meta">${{esc(r.run_id)}} · ${{esc(r.sampling)}}</div>
        <div>${{esc(r.notes || '')}}</div>
        ${{corrTag}}${{heCorrTag}}
      </div>
    `;
  }}).join('');
}}

document.querySelectorAll('.controls button').forEach(btn => btn.onclick = () => {{
  document.querySelectorAll('.controls button').forEach(b => b.classList && b.classList.remove('active'));
  if (btn.classList) btn.classList.add('active');
  curFilter = btn.dataset.filter;
  render();
}});
document.getElementById('searchBox').oninput = render;
bindSortHeaders();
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
    svg_text = overview_svg(runs)
    svg_hash = hashlib.sha256(svg_text.encode("utf-8")).hexdigest()[:8]
    (assets / "score-atlas.svg").write_text(svg_text, encoding="utf-8")
    ledger_text = ledger_svg(runs)
    ledger_hash = hashlib.sha256(ledger_text.encode("utf-8")).hexdigest()[:8]
    (assets / "full-ledger.svg").write_text(ledger_text, encoding="utf-8")
    nt_text = nothink_he_svg(runs)
    nt_hash = hashlib.sha256(nt_text.encode("utf-8")).hexdigest()[:8] if nt_text else ""
    if nt_text:
        (assets / "nothink-humaneval.svg").write_text(nt_text, encoding="utf-8")
    (ROOT / "README.md").write_text(build_readme(runs, hw, svg_hash, ledger_hash, nt_hash), encoding="utf-8")
    (ROOT / "docs" / "index.html").write_text(build_html(runs, hw), encoding="utf-8")
    print(f"Built README.md and docs/index.html from {len(runs)} runs cleanly.")


if __name__ == "__main__":
    main()
