"""Dependency-free, source-backed presentation assets for BenchStack."""
from html import escape

COLORS = ['#a99bff', '#49dfbd', '#64b5ff', '#ffb86b', '#f582ae', '#d7dd80']


def overview_svg(runs):
    """README small multiples: independent axes, native scores, no composite."""
    metrics = [('tooleval', 'ToolEval', '/ 100'),
               ('humaneval_plus', 'HumanEval+', '%'),
               ('hermes20', 'HermesAgent-20', '/ 100'),
               ('aa_omniscience', 'AA-Omniscience', 'index · −100 to 100'),
               ('aa_lcr', 'AA-LCR', '%'),
               ('tb21_s01', 'Terminal-Bench 2.1 S1', '%')]
    height = 960 + max(0, len(runs) - 6) * 26
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">',
           '<title id="title">BenchStack benchmark score atlas</title>',
           '<desc id="desc">Six independent score charts. Missing results are omitted, not zero. Colors identify runs. Workloads, judges and scoring denominators differ; see the full tables and run notes.</desc>',
           '<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#121a30"/><stop offset="1" stop-color="#090e1b"/></linearGradient></defs>',
           f'<rect width="1200" height="{height}" rx="24" fill="url(#bg)"/>',
           '<g font-family="system-ui,Segoe UI,sans-serif" fill="#eef3ff">',
           '<text x="40" y="48" font-size="13" fill="#49dfbd" letter-spacing="3">HAWGAUTO / LOCAL AI OBSERVATORY</text>',
           '<text x="40" y="105" font-size="48" font-weight="800">BenchStack</text>',
           '<text x="40" y="138" font-size="17" fill="#b0bdd4">Real models. Local silicon. The numbers, in view.</text>',
           f'<text x="1160" y="98" text-anchor="end" font-size="18" fill="#b0bdd4">{len(runs)} configurations · GPU + NPU</text>']
    for i, (key, title, unit) in enumerate(metrics):
        x, y = 40 + (i % 3) * 382, 175 + (i // 3) * 240
        out += [f'<rect x="{x}" y="{y}" width="358" height="220" rx="14" fill="#141e32" stroke="#2b3853"/>',
                f'<text x="{x+18}" y="{y+29}" font-size="18" font-weight="700">{title}</text>',
                f'<text x="{x+18}" y="{y+49}" font-size="12" fill="#b0bdd4">{escape(unit)} · higher is better</text>']
        lo = -100 if key == 'aa_omniscience' else 0
        def pos(v):
            return x + 65 + (v - lo) / (100 - lo) * 235
        for tick in [lo, (lo+100)/2, 100]:
            xx = pos(tick)
            out += [f'<path d="M{xx} {y+64}v128" stroke="#33405a"/>',
                    f'<text x="{xx}" y="{y+207}" text-anchor="middle" font-size="11" fill="#b0bdd4">{tick:g}</text>']
        values = [(j, r['scores'][key]) for j, r in enumerate(runs) if r.get('scores', {}).get(key, {}).get('score') is not None]
        for row, (j, obj) in enumerate(values):
            yy = y + 78 + row * min(24, 110/max(1,len(values)))
            value = obj['score']
            a, b = sorted([pos(0), pos(value)])
            out += [f'<text x="{x+18}" y="{yy+4}" font-size="12" fill="{COLORS[j%len(COLORS)]}">{j+1:02}</text>',
                    f'<rect x="{a}" y="{yy-6}" width="{max(1,b-a)}" height="12" rx="3" fill="{COLORS[j%len(COLORS)]}" opacity=".8"/>',
                    f'<text x="{x+342}" y="{yy+4}" text-anchor="end" font-size="12">{value:g}</text>']
    for j, r in enumerate(runs):
        yy = 693 + j * 26
        out += [f'<circle cx="49" cy="{yy-4}" r="5" fill="{COLORS[j%len(COLORS)]}"/>',
                f'<text x="65" y="{yy}" font-size="14">{j+1:02}  {escape(r["model_name"])}</text>',
                f'<text x="1160" y="{yy}" text-anchor="end" font-size="12" fill="#b0bdd4">{escape(r["concurrency_mode"])}</text>']
    out += [f'<text x="40" y="{height-70}" font-size="13" fill="#b0bdd4">Source: data/runs/*.json · No composite ranking. Missing scores are omitted, not zero.</text>',
            f'<text x="40" y="{height-46}" font-size="13" fill="#b0bdd4">Descriptive comparison: concurrency, co-residency and judges differ. TB2.1: Halogen 4/7 scored; others /8.</text>',
            f'<text x="40" y="{height-22}" font-size="13" fill="#b0bdd4">Native benchmark scores retained. Full conditions, raw denominators and timings in the dashboard and source tables.</text>', '</g></svg>']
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
.chart-row { margin-top: 18px; }
.chart-label { display: flex; justify-content: space-between; gap: 16px; font-size: 13px; margin-bottom: 6px; }
.chart-label span { overflow-wrap: anywhere; }
.chart-label strong { white-space: nowrap; font-variant-numeric: tabular-nums; }
.track { height: 13px; position: relative; background: #253148; border-radius: 4px; overflow: hidden; }
.bar { position: absolute; height: 100%; min-width: 2px; border-radius: 4px; }
.zero { position: absolute; top: 0; bottom: 0; width: 1px; background: #eef3ff; z-index: 1; }
.row-meta { color: #acbad0; font-size: 11px; line-height: 1.65; margin-top: 5px; overflow-wrap: anywhere; }
.axis { display: flex; justify-content: space-between; color: #acbad0; font-size: 11px; margin-top: 15px; border-top: 1px solid #34445f; padding-top: 5px; }
.notice { border-left: 3px solid #ffb86b; background: #1b2333; padding: 14px 18px; color: #c1cce0; font-size: 13px; line-height: 1.7; margin: 18px 0; }
.empty { padding: 30px 0; color: #acbad0; }
.notes-grid { grid-template-columns: repeat(auto-fit,minmax(min(100%,340px),1fr)); }
.note-meta { overflow-wrap: anywhere; }
:focus-visible { outline: 2px solid #49dfbd; outline-offset: 4px; }
a { color: #8bc8ff; }
@media(max-width:760px) { .chart-grid { grid-template-columns: 1fr; } .stats { gap: 8px; } .stat { padding: 14px; } .stat strong { font-size: 28px; } .wrap { padding: 24px 14px; } .chart-card { padding: 18px; } .hw-pill { width: 100%; } }
"""

SECTION = """
<div class="stats" id="stats" aria-live="polite"></div>
<div class="section-head"><h2>The benchmark atlas</h2><label>Explore a suite <select id="chartMetric" aria-label="Chart benchmark"></select></label></div>
<p class="chart-copy">Native scores, suite wall time, and recorded memory. Filters apply to every chart and the full leaderboard below. Hover a bar for its source run ID.</p>
<div class="notice">Compare conditions, not just bar lengths. Solo and batched/co-generation runs coexist here; judges and quantization differ. Wall time is full-suite elapsed time, not decode throughput or an isolated engine speedup. TB2.1 Halogen uses 4/7 scored (4/8 raw); other scored runs use /8. Missing results are never plotted as zero.</div>
<div class="chart-grid">
 <section class="chart-card"><h3 id="scoreHeading">Benchmark score</h3><div class="chart-copy" id="scoreDefinition"></div><div id="scoreChart"></div></section>
 <section class="chart-card"><h3>Time to complete the suite</h3><div class="chart-copy">Recorded wall-clock minutes · lower is better · mixed workload conditions</div><div id="wallChart"></div></section>
 <section class="chart-card wide"><h3>Memory footprint</h3><div class="chart-copy">Recorded configuration memory in GiB, not a uniform peak-RSS measurement. Fixed pools and runtime allocations differ; missing values omitted.</div><div id="memoryChart"></div></section>
</div>
<div class="section-head"><h2>Full result ledger</h2><span class="chart-copy">Click a column to sort · gold = highest displayed score, not matched-condition winner</span></div>
"""

JS = r"""
const COLORS = ['#a99bff','#49dfbd','#64b5ff','#ffb86b','#f582ae','#d7dd80'];
const colorOf = r => COLORS[DATA.runs.findIndex(x => x.run_id === r.run_id) % COLORS.length];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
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
    <div class="chart-label"><span>${esc(r.model_name)}</span><strong style="color:${colorOf(r)}">${esc(value)} ${unit}</strong></div>
    <div class="track" title="${esc(r.run_id)}: ${esc(value)} ${unit}"><i class="zero" style="left:${pos(0)}%"></i><i class="bar" style="left:${start}%;width:${width}%;background:${colorOf(r)}"></i></div>
    <div class="row-meta">${esc(detail)}</div></div>`;
 }).join('') + `<div class="axis"><span>${low} ${unit}</span><span>${high} ${unit}</span></div>`;
}
function renderCharts(rows) {
 const key = chartSelect.value, meta = DATA.benchmarks.find(b => b.id === key);
 const coverage = rows.reduce((n,r) => n + DATA.benchmarks.filter(b => r.scores?.[b.id]?.score != null).length,0);
 document.getElementById('stats').innerHTML = `<div class="stat"><strong>${rows.length}</strong><span>visible configurations</span></div><div class="stat"><strong>${coverage}</strong><span>recorded suite scores</span></div><div class="stat"><strong>${new Set(rows.map(r=>r.model_family)).size}</strong><span>model families</span></div>`;
 document.getElementById('scoreHeading').textContent = meta.name;
 document.getElementById('scoreDefinition').textContent = `${meta.description} Higher is better. Each suite keeps its native scale.`;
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
