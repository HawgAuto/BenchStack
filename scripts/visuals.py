"""Dependency-free, source-backed presentation assets for BenchStack."""
from html import escape
from textwrap import wrap

COLORS = ['#a99bff', '#49dfbd', '#64b5ff', '#ffb86b', '#f582ae', '#d7dd80']


def display_label(run):
    """Model name with its recorded active memory inside the config parens.

    "ERNIE-5.5-Flash (HTR v3)" + 96 GiB -> "ERNIE-5.5-Flash (HTR v3 · 96 GiB)".
    Runs without a recorded figure keep their plain name.
    """
    name = run['model_name']
    mem = run.get('memory_gib')
    if mem is None:
        return name
    tag = f'{mem:g} GiB'
    base, sep, suffix = name.partition(' (')
    if sep and suffix.endswith(')'):
        return f'{base} ({suffix[:-1]} · {tag})'
    return f'{name} ({tag})'



def overview_svg(runs):
    """README small multiples: independent axes, native scores, no composite."""
    metrics = [('tooleval', 'ToolEval', '/ 100'),
               ('humaneval_plus', 'HumanEval+', '%'),
               ('hermes20', 'HermesAgent-20', '/ 100'),
               ('aa_omniscience', 'AA-Omniscience', 'index · −100 to 100'),
               ('aa_lcr', 'AA-LCR', '%'),
               ('tb21_s01', 'Terminal-Bench 2.1 S1', '%')]
    # Keep the configuration suffix visible: several runs share one base model.
    labels = []
    for run in runs:
        label = display_label(run)
        base, sep, suffix = label.partition(' (')
        labels.append(wrap(base, 24) + (wrap('(' + suffix, 24) if sep else []))
    row_h = 12 + 17 * max((len(lines) for lines in labels), default=1)
    panels = []
    for key, title, unit in metrics:
        rows = [(j, score) for j, run in enumerate(runs)
                if (score := run.get('scores', {}).get(key, {}).get('score')) is not None]
        rows.sort(key=lambda item: -item[1])  # Stable source order for tied scores.
        panels.append((key, title, unit, rows))
    band_heights = [108 + row_h * max(1, len(left[3]), len(right[3]))
                    for left, right in zip(panels[::2], panels[1::2])]
    plotted = {j for _, _, _, rows in panels for j, _ in rows}
    absent = [f"No score in these six suites: {run['model_name']}" for j, run in enumerate(runs) if j not in plotted]
    absence_lines = [line for note in absent for line in wrap(note, 115)]
    footer_y = 160 + sum(h + 18 for h in band_heights)
    height = footer_y + 22 * len(absence_lines) + 84
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">',
           '<title id="title">BenchStack benchmark score atlas</title>',
           '<desc id="desc">Six independent charts, ranked highest score first. Each bar shows its model, configuration and score. Missing results are omitted, not zero.</desc>',
           '<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#121a30"/><stop offset="1" stop-color="#090e1b"/></linearGradient></defs>',
           f'<rect width="1200" height="{height}" rx="24" fill="url(#bg)"/>',
           '<g font-family="system-ui,Segoe UI,sans-serif" fill="#eef3ff">',
           '<text x="40" y="48" font-size="13" fill="#49dfbd" letter-spacing="3">HAWGAUTO / LOCAL AI OBSERVATORY</text>',
           '<text x="40" y="104" font-size="48" font-weight="800">BenchStack</text>',
           '<text x="40" y="137" font-size="17" fill="#b0bdd4">Highest score first in each benchmark.</text>',
           f'<text x="1160" y="98" text-anchor="end" font-size="18" fill="#b0bdd4">{len(runs)} configurations · GPU + NPU</text>']
    for i, (key, title, unit, rows) in enumerate(panels):
        band = i // 2
        x, y = 40 + (i % 2) * 570, 160 + sum(h + 18 for h in band_heights[:band])
        h = band_heights[band]
        out += [f'<g data-metric="{key}" transform="translate({x} {y})">',
                f'<rect width="550" height="{h}" rx="14" fill="#141e32" stroke="#2b3853"/>',
                f'<text x="18" y="32" font-size="20" font-weight="700">{title}</text>',
                f'<text x="18" y="53" font-size="14" fill="#b0bdd4">{escape(unit)} · higher is better</text>']
        lo = -100 if key == 'aa_omniscience' else 0

        def pos(value):
            return 225 + (value - lo) / (100 - lo) * 246

        for tick in [lo, (lo+100)/2, 100]:
            xx = pos(tick)
            out += [f'<path d="M{xx} 69V{h-30}" stroke="#33405a"/>',
                    f'<text x="{xx}" y="{h-12}" text-anchor="middle" font-size="12" fill="#b0bdd4">{tick:g}</text>']
        if not rows:
            out.append('<text x="18" y="97" font-size="15" fill="#b0bdd4">No recorded scores</text>')
        for row, (j, value) in enumerate(rows):
            cy = 69 + (row + .5) * row_h
            a, b = sorted([pos(0), pos(value)])
            spans = ''.join(f'<tspan x="18" dy="{17 if n else 0}">{" " if n else ""}{escape(line)}</tspan>'
                            for n, line in enumerate(labels[j]))
            baseline = cy + 5 - (len(labels[j])-1) * 8.5
            out += ['<g class="chart-row">',
                    f'<text class="model-name" x="18" y="{baseline}" font-size="15">{spans}</text>',
                    f'<rect x="{a}" y="{cy-6}" width="{b-a}" height="12" rx="3" fill="{COLORS[j%len(COLORS)]}"/>',
                    f'<text class="score" x="532" y="{cy+5}" text-anchor="end" font-size="15">{value:g}</text>', '</g>']
        out.append('</g>')
    for n, line in enumerate(absence_lines):
        out.append(f'<text x="40" y="{footer_y+16+22*n}" font-size="14" fill="#b0bdd4">{escape(line)}</text>')
    out += [f'<text x="40" y="{height-62}" font-size="14" fill="#b0bdd4">Source: data/runs/*.json · No composite ranking. Missing scores are omitted, not zero.</text>',
            f'<text x="40" y="{height-39}" font-size="14" fill="#b0bdd4">Concurrency, co-residency and judges differ. TB2.1: Halogen 4/7 scored; others /8.</text>',
            f'<text x="40" y="{height-16}" font-size="14" fill="#b0bdd4">See the dashboard and source tables for full run conditions, raw denominators and timings.</text>', '</g></svg>']
    return '\n'.join(out)


CSS = """
body { background: radial-gradient(ellipse at 15% 0%, #1a2543 0, transparent 45%), #090e19; }
.wrap { max-width: 1560px; padding-top: 48px; }
header { align-items: center; padding-bottom: 32px; }
h1 { font-size: clamp(36px, 6vw, 64px); letter-spacing: -.055em; }
h1::before { content: 'HAWGAUTO / LOCAL AI OBSERVATORY'; display: block; font-size: 11px; letter-spacing: .24em; color: #49dfbd; margin-bottom: 14px; }
.sub { max-width: 720px; line-height: 1.7; }
.stats { display: grid; grid-template-columns: repeat(3,1fr); gap: 16px; margin: 24px 0; }
.stat { border: 1px solid #2b3853; border-radius: 16px; padding: 20px 24px; background: linear-gradient(125deg,#1b2840,#121826); }
.stat strong { display: block; font-size: 36px; letter-spacing: -.04em; color: #b5a8ff; }
.stat span, .chart-copy { color: #acbad0; font-size: 13px; line-height: 1.7; }
.section-head { display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; margin: 32px 0 14px; }
h2 { font-size: 23px; letter-spacing: -.025em; margin: 0; }
.chart-grid { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 18px; margin-bottom: 24px; }
.chart-card { padding: 24px; border: 1px solid #2b3853; border-radius: 18px; background: linear-gradient(145deg,#172136,#101725); min-width: 0; }
.chart-card h3 { margin: 0 0 4px; font-size: 18px; }
.chart-card.wide { grid-column: 1 / -1; }
.chart-plot { display: grid; grid-template-columns: minmax(0,min(38%,16rem)) minmax(0,1fr) max-content; column-gap: clamp(6px,1vw,14px); }
.chart-row { grid-column: 1 / -1; display: grid; grid-template-columns: subgrid; align-items: center; margin-top: 18px; }
.chart-label { overflow-wrap: anywhere; font-size: 13px; }
.chart-value { text-align: right; white-space: nowrap; font-size: 13px; font-variant-numeric: tabular-nums; }
.track { height: 13px; position: relative; background: #253148; border-radius: 4px; overflow: hidden; }
.bar { position: absolute; height: 100%; min-width: 2px; border-radius: 4px; }
.zero { position: absolute; top: 0; bottom: 0; width: 1px; background: #eef3ff; z-index: 1; }
.row-meta { grid-column: 1 / -1; color: #acbad0; font-size: 11px; line-height: 1.65; margin-top: 5px; overflow-wrap: anywhere; }
.axis { grid-column: 2; display: flex; justify-content: space-between; color: #acbad0; font-size: 11px; margin-top: 15px; border-top: 1px solid #34445f; padding-top: 5px; }
.notice { border-left: 3px solid #ffb86b; background: #1b2333; padding: 14px 18px; color: #c1cce0; font-size: 13px; line-height: 1.7; margin: 18px 0; }
.empty { grid-column: 1 / -1; padding: 30px 0; color: #acbad0; }
.notes-grid { grid-template-columns: repeat(auto-fit,minmax(min(100%,340px),1fr)); }
.note-meta { overflow-wrap: anywhere; }
:focus-visible { outline: 2px solid #49dfbd; outline-offset: 4px; }
a { color: #8bc8ff; }
@media(max-width:760px) { .chart-grid { grid-template-columns: 1fr; } .stats { gap: 8px; } .stat { padding: 14px; } .stat strong { font-size: 28px; } .wrap { padding: 24px 14px; } .chart-card { padding: 18px; } .hw-pill { width: 100%; } }
"""

SECTION = """
<div class="stats" id="stats" aria-live="polite"></div>
<div class="section-head"><h2>The benchmark atlas</h2><label>Explore a suite <select id="chartMetric" aria-label="Chart benchmark"></select></label></div>
<p class="chart-copy">Native scores, suite wall time, and recorded active memory (shown after the config in each chart label). Filters apply to every chart and the full leaderboard below. Hover a bar for its source run ID.</p>
<div class="notice">Compare conditions, not just bar lengths. Solo and batched/co-generation runs coexist here; judges and quantization differ. Wall time is full-suite elapsed time, not decode throughput or an isolated engine speedup. TB2.1 Halogen uses 4/7 scored (4/8 raw); other scored runs use /8. Missing results are never plotted as zero.</div>
<div class="chart-grid">
 <section class="chart-card"><h3 id="scoreHeading">Benchmark score</h3><div class="chart-copy" id="scoreDefinition"></div><div class="chart-plot" id="scoreChart"></div></section>
 <section class="chart-card"><h3>Time to complete the suite</h3><div class="chart-copy">Recorded wall-clock minutes · lower is better · mixed workload conditions</div><div class="chart-plot" id="wallChart"></div></section>
 <section class="chart-card wide"><h3>Memory footprint</h3><div class="chart-copy">Active memory in GiB as recorded for each configuration: VRAM + GTT in use for GPU runs, host RAM for NPU runs. Not a uniform peak-RSS measurement — fixed pools and runtime allocations differ; missing values omitted.</div><div class="chart-plot" id="memoryChart"></div></section>
</div>
<div class="section-head"><h2>Full result ledger</h2><span class="chart-copy">Click a column to sort · gold = highest displayed score, not matched-condition winner</span></div>
"""

JS = r"""
const COLORS = ['#a99bff','#49dfbd','#64b5ff','#ffb86b','#f582ae','#d7dd80'];
const colorOf = r => COLORS[DATA.runs.findIndex(x => x.run_id === r.run_id) % COLORS.length];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const labelOf = r => {
 if (r.memory_gib == null) return r.model_name;
 const mem = `${Number(r.memory_gib)} GiB`, cut = r.model_name.lastIndexOf(')');
 return (r.model_name.includes('(') && cut > 0)
   ? `${r.model_name.slice(0,cut)} \u00b7 ${mem})`
   : `${r.model_name} (${mem})`;
};
const chartSelect = document.getElementById('chartMetric');
chartSelect.innerHTML = DATA.benchmarks.map(b => `<option value="${esc(b.id)}">${esc(b.name)}</option>`).join('');
chartSelect.value = 'hermes20';
chartSelect.onchange = render;
function chartRows(target, items, low, high, unit) {
 const node = document.getElementById(target);
 if (!items.length) { node.innerHTML = '<div class="empty">No recorded values for this selection.</div>'; return; }
 const pos = v => (v-low)/(high-low)*100;
 node.innerHTML = items.map(({r,value,detail}) => {
   const start = Math.min(pos(0),pos(value)), width = Math.abs(pos(value)-pos(0));
   return `<div class="chart-row" data-run="${esc(r.run_id)}" data-value="${value}">
    <span class="chart-label">${esc(labelOf(r))}</span>
    <div class="track" title="${esc(r.run_id)}: ${esc(value)} ${unit}"><i class="zero" style="left:${pos(0)}%"></i><i class="bar" style="left:${start}%;width:${width}%;background:${colorOf(r)}"></i></div>
    <strong class="chart-value" style="color:${colorOf(r)}">${esc(value)} ${unit}</strong>
    <div class="row-meta">${esc(detail)}</div></div>`;
 }).join('') + `<div class="axis"><span>${low} ${unit}</span><span>${high} ${unit}</span></div>`;
}
function renderCharts(rows) {
 const key = chartSelect.value, meta = DATA.benchmarks.find(b => b.id === key);
 const coverage = rows.reduce((n,r) => n + DATA.benchmarks.filter(b => r.scores?.[b.id]?.score != null).length,0);
 document.getElementById('stats').innerHTML = `<div class="stat"><strong>${rows.length}</strong><span>visible configurations</span></div><div class="stat"><strong>${coverage}</strong><span>recorded suite scores</span></div><div class="stat"><strong>${new Set(rows.map(r=>r.model_family)).size}</strong><span>model families</span></div>`;
 document.getElementById('scoreHeading').textContent = meta.name;
 document.getElementById('scoreDefinition').textContent = `${meta.description} Highest score first. Each suite keeps its native scale.`;
 const detail = (r,s) => `${r.accelerator_class.toUpperCase()} · ${r.concurrency_mode} · suite B=${s.concurrency ?? '?'}${s.judge ? ' · judge: '+s.judge : ''}${s.raw ? ' · '+s.raw : ''}`;
 const scored = rows.filter(r => r.scores?.[key]?.score != null).map(r => ({r,value:r.scores[key].score,detail:detail(r,r.scores[key])})).sort((a,b)=>b.value-a.value);
 const lo = key === 'aa_omniscience' ? -100 : 0;
 const hi = key === 'agentperf' ? Math.max(1,...scored.map(x=>x.value))*1.1 : 100;
 chartRows('scoreChart',scored,lo,hi,meta.unit === '/ 100' ? 'pts' : esc(meta.unit));
 const timed = rows.filter(r => r.scores?.[key]?.wall_s != null).map(r => ({r,value:Number((r.scores[key].wall_s/60).toFixed(2)),detail:detail(r,r.scores[key])+' · '+r.scores[key].wall_s+' seconds'})).sort((a,b)=>a.value-b.value);
 chartRows('wallChart',timed,0,Math.ceil(Math.max(1,...timed.map(x=>x.value))*1.1),'min');
 const memory = rows.filter(r=>r.memory_gib != null).map(r=>({r,value:r.memory_gib,detail:r.engine+' · '+r.concurrency_mode})).sort((a,b)=>a.value-b.value);
 chartRows('memoryChart',memory,0,Math.ceil(Math.max(1,...memory.map(x=>x.value))*1.1),'GiB');
}
"""
