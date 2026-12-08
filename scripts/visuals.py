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
    ap_rows = [(j, score) for j, run in enumerate(runs)
               if (score := run.get('scores', {}).get('agentperf', {}).get('score')) is not None]
    ap_rows.sort(key=lambda item: -item[1])
    band_heights = [108 + row_h * max(1, len(left[3]), len(right[3]))
                    for left, right in zip(panels[::2], panels[1::2])]
    ap_band_h = (108 + row_h * len(ap_rows)) if ap_rows else 0
    plotted = {j for _, _, _, rows in panels for j, _ in rows} | {j for j, _ in ap_rows}
    absent = [f"No recorded scores yet: {run['model_name']}" for j, run in enumerate(runs) if j not in plotted]
    absence_lines = [line for note in absent for line in wrap(note, 115)]
    footer_y = 160 + sum(h + 18 for h in band_heights) + (ap_band_h + 18 if ap_band_h else 0)
    height = footer_y + 22 * len(absence_lines) + 84
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">',
           '<title id="title">BenchStack benchmark score atlas</title>',
           '<desc id="desc">Independent benchmark charts, ranked highest score first. Each bar shows its model, configuration and score. Missing results are omitted, not zero.</desc>',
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
    if ap_rows:
        y = 160 + sum(h + 18 for h in band_heights)
        h = ap_band_h
        max_ap = max(v for _, v in ap_rows)
        ap_hi = max(20, int(((max_ap * 1.15) + 9) // 10) * 10)
        out += [f'<g data-metric="agentperf" transform="translate(40 {y})">',
                f'<rect width="1120" height="{h}" rx="14" fill="#141e32" stroke="#2b3853"/>',
                '<text x="18" y="32" font-size="20" font-weight="700">AA-AgentPerf-Local (B=1 Multi-Turn Agentic Serving)</text>',
                '<text x="18" y="53" font-size="14" fill="#b0bdd4">output tok/s (recorded policy, 168 turns up to ~58K ctx) · higher is better</text>']

        def pos_ap(value):
            return 280 + (value / ap_hi) * 520

        for tick in [0, ap_hi / 4, ap_hi / 2, ap_hi * 3 / 4, ap_hi]:
            xx = pos_ap(tick)
            out += [f'<path d="M{xx} 69V{h-30}" stroke="#33405a"/>',
                    f'<text x="{xx}" y="{h-12}" text-anchor="middle" font-size="12" fill="#b0bdd4">{tick:g}</text>']
        for row, (j, value) in enumerate(ap_rows):
            cy = 69 + (row + .5) * row_h
            a, b = pos_ap(0), pos_ap(value)
            spans = ''.join(f'<tspan x="18" dy="{17 if n else 0}">{" " if n else ""}{escape(line)}</tspan>'
                            for n, line in enumerate(labels[j]))
            baseline = cy + 5 - (len(labels[j])-1) * 8.5
            ap_obj = runs[j]['scores']['agentperf']
            e2e = ap_obj.get('e2e_tps')
            ttft = ap_obj.get('ttft_p50_ms')
            extra = ''
            if e2e is not None and ttft is not None:
                extra = f' · E2E {e2e:g} · TTFT {ttft:.0f}ms'
            elif e2e is not None:
                extra = f' · E2E {e2e:g}'
            out += ['<g class="chart-row">',
                    f'<text class="model-name" x="18" y="{baseline}" font-size="15">{spans}</text>',
                    f'<rect x="{a}" y="{cy-6}" width="{max(2, b-a)}" height="12" rx="3" fill="{COLORS[j%len(COLORS)]}"/>',
                    f'<text class="score" x="1102" y="{cy+5}" text-anchor="end" font-size="14">{value:g} t/s{escape(extra)}</text>', '</g>']
        out.append('</g>')
    for n, line in enumerate(absence_lines):
        out.append(f'<text x="40" y="{footer_y+16+22*n}" font-size="14" fill="#b0bdd4">{escape(line)}</text>')
    out += [f'<text x="40" y="{height-62}" font-size="14" fill="#b0bdd4">Source: data/runs/*.json · No composite ranking. Missing scores are omitted, not zero.</text>',
            f'<text x="40" y="{height-39}" font-size="14" fill="#b0bdd4">Concurrency, co-residency and judges differ. All TB2.1 Shard 1 runs are 8/8 scored.</text>',
            f'<text x="40" y="{height-16}" font-size="14" fill="#b0bdd4">See the dashboard and source tables for full run conditions, raw denominators and timings.</text>', '</g></svg>']
    return '\n'.join(out)




def model_size_rank(run):
    """Descending sort key by model + resident PLE weight footprint (memory_gib)."""
    val = run.get('memory_gib')
    if val is None:
        val = run.get('weight_size_gb')
    return (-(float(val) if val is not None else -1.0), run['model_name'], run['run_id'])

def ledger_svg(runs):
    """Dark-theme Full Ledger SVG card matching the interactive dashboard's Full Ledger mode."""
    metrics = [
        ('tooleval', 'TOOLEVAL', ''),
        ('humaneval_plus', 'HUMANEVAL+', '%'),
        ('hermes20', 'HERMES20', ''),
        ('aa_omniscience', 'AA-OMNI', ''),
        ('aa_lcr', 'AA-LCR', '%'),
        ('tb21_s01', 'TB2.1 S1', '%'),
        ('agentperf', 'AGENTPERF', ' t/s'),
    ]
    ordered = sorted(runs, key=model_size_rank)
    best = {}
    for key, _, _ in metrics:
        vals = [r.get('scores', {}).get(key, {}).get('score') for r in ordered]
        vals = [v for v in vals if v is not None]
        if vals:
            best[key] = max(vals)

    W = 1480
    header_h = 136
    thead_h = 40
    row_h = 68
    footer_h = 54
    H = header_h + thead_h + row_h * max(1, len(ordered)) + footer_h

    # Column x-positions (left-aligned for text cols, right-aligned for numeric cols)
    c_model = 28
    c_engine = 328
    c_accel = 516
    c_mode = 584
    c_mem = 758  # right-aligned
    score_xs = [854, 956, 1054, 1152, 1244, 1344, 1456]  # right-aligned centers/edges
    bar_w = 78

    def trunc(txt, n):
        txt = str(txt or '')
        return txt if len(txt) <= n else txt[: n - 1] + '\u2026'

    def fmt_sub(m, obj):
        if m == 'aa_omniscience':
            acc = obj.get('accuracy_pct')
            hall = obj.get('hallucination_pct')
            if acc is not None and hall is not None:
                return f'{acc:g}% / {hall:g}%'
        elif m == 'agentperf':
            e2e = obj.get('e2e_tps')
            wall = obj.get('wall_s')
            if e2e is not None and wall is not None:
                return f'E2E {e2e:g} \u00b7 {wall/60:.1f}m'
            if e2e is not None:
                return f'E2E {e2e:g} t/s'
        else:
            raw = obj.get('raw') or ''
            # Keep raw compact for cell width
            if ' (' in raw:
                raw = raw.split(' (', 1)[0]
            wall = obj.get('wall_s')
            if raw and wall:
                return f'{raw} \u00b7 {wall/60:.1f}m'
            if raw:
                return raw
            if wall:
                return f'{wall/60:.1f}m'
        return ''

    def pct_of(m, val):
        if m == 'aa_omniscience':
            return max(4.0, min(100.0, (val + 100.0) / 2.0))
        if m == 'agentperf':
            top = best.get('agentperf') or 1.0
            return max(4.0, min(100.0, (val / top) * 100.0))
        return max(4.0, min(100.0, float(val)))

    now = max((r.get('date', '') for r in ordered), default='unknown')
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="ltitle ldesc">',
        '<title id="ltitle">BenchStack Full Ledger</title>',
        '<desc id="ldesc">Full Ledger comparison table of all verified local model and engine benchmarks across ToolEval, HumanEval+, Hermes20, AA-Omniscience, AA-LCR, TB2.1 S1, and AA-AgentPerf-Local.</desc>',
        '<defs><linearGradient id="lbg" x2="1" y2="1"><stop stop-color="#121a30"/><stop offset="1" stop-color="#090e1b"/></linearGradient></defs>',
        f'<rect width="{W}" height="{H}" rx="20" fill="url(#lbg)"/>',
        '<g font-family="system-ui,-apple-system,Segoe UI,sans-serif" fill="#eef3ff">',
        '<text x="28" y="38" font-size="12" font-weight="700" fill="#49dfbd" letter-spacing="2.8">HAWGAUTO / LOCAL AI OBSERVATORY</text>',
        '<text x="28" y="84" font-size="38" font-weight="800">BenchStack \u2014 Full Ledger</text>',
        '<text x="28" y="112" font-size="14" fill="#9fb0ca">All verified local model + engine + accelerator runs on AMD Strix Halo (gfx1151 GPU + XDNA2 Zero-GPU NPU) \u00b7 gold = highest displayed score</text>',
        f'<text x="{W-28}" y="76" text-anchor="end" font-size="15" fill="#9fb0ca">{len(ordered)} configurations \u00b7 latest {escape(now)}</text>',
        # Table container
        f'<rect x="16" y="{header_h}" width="{W-32}" height="{thead_h + row_h * max(1, len(ordered))}" rx="14" fill="#0f1728" stroke="#25344f"/>',
        f'<path d="M16 {header_h + thead_h} H{W-16}" stroke="#25344f"/>',
    ]

    # Header labels
    hy = header_h + 25
    out += [
        f'<text x="{c_model}" y="{hy}" font-size="11.5" font-weight="700" fill="#8fa3c0" letter-spacing="0.8">MODEL + QUANT</text>',
        f'<text x="{c_engine}" y="{hy}" font-size="11.5" font-weight="700" fill="#8fa3c0" letter-spacing="0.8">ENGINE</text>',
        f'<text x="{c_accel}" y="{hy}" font-size="11.5" font-weight="700" fill="#8fa3c0" letter-spacing="0.8">ACCEL</text>',
        f'<text x="{c_mode}" y="{hy}" font-size="11.5" font-weight="700" fill="#8fa3c0" letter-spacing="0.8">MODE</text>',
        f'<text x="{c_mem}" y="{hy}" text-anchor="end" font-size="11.5" font-weight="700" fill="#8fa3c0" letter-spacing="0.8">MODEL MEM</text>',
    ]
    for (key, label, _), sx in zip(metrics, score_xs):
        out.append(f'<text x="{sx}" y="{hy}" text-anchor="end" font-size="11.5" font-weight="700" fill="#8fa3c0" letter-spacing="0.6">{label} \u2191</text>')

    # Rows
    for idx, r in enumerate(ordered):
        ry = header_h + thead_h + idx * row_h
        if idx > 0:
            out.append(f'<path d="M16 {ry} H{W-16}" stroke="#1c2940"/>')
        if idx % 2 == 1:
            out.append(f'<rect x="17" y="{ry+1}" width="{W-34}" height="{row_h-2}" fill="#121d33" opacity="0.55"/>')

        col = COLORS[idx % len(COLORS)]
        ac = (r.get('accelerator_class') or 'gpu').lower()
        mem = f"{r['memory_gib']:g} GiB" if r.get('memory_gib') is not None else '\u2014'
        q_sub = trunc(r.get('quantization', ''), 44)
        e_sub = f"{r.get('date', '')} \u00b7 {r.get('status', '')}"
        mode_txt = trunc(r.get('concurrency_mode', ''), 20)

        # Model + Quant
        out += [
            f'<circle cx="{c_model + 5}" cy="{ry + 25}" r="5" fill="{col}"/>',
            f'<text x="{c_model + 17}" y="{ry + 30}" font-size="14" font-weight="700" fill="#eef3ff">{escape(trunc(r["model_name"], 34))}</text>',
            f'<text x="{c_model + 17}" y="{ry + 49}" font-size="11.5" fill="#8fa3c0">{escape(q_sub)}</text>',
            # Engine
            f'<text x="{c_engine}" y="{ry + 30}" font-size="13" fill="#dbe6fa">{escape(trunc(r.get("engine", ""), 26))}</text>',
            f'<text x="{c_engine}" y="{ry + 49}" font-size="11.5" fill="#8fa3c0">{escape(e_sub)}</text>',
        ]

        # Accel pill badge
        if ac == 'npu':
            bfill, bstroke, btxt = '#11332c', '#2b7a68', '#49dfbd'
        else:
            bfill, bstroke, btxt = '#351929', '#7d3457', '#ff8fb3'
        out += [
            f'<rect x="{c_accel}" y="{ry + 20}" width="48" height="22" rx="11" fill="{bfill}" stroke="{bstroke}"/>',
            f'<text x="{c_accel + 24}" y="{ry + 35}" text-anchor="middle" font-size="11" font-weight="700" fill="{btxt}">{ac.upper()}</text>',
            # Mode & Active Mem
            f'<text x="{c_mode}" y="{ry + 35}" font-size="12.5" fill="#c9d6eb">{escape(mode_txt)}</text>',
            f'<text x="{c_mem}" y="{ry + 35}" text-anchor="end" font-size="13" font-weight="600" fill="#dbe6fa">{escape(mem)}</text>',
        ]

        # Score cells with heat bars
        sc = r.get('scores') or {}
        for (m, _, suf), sx in zip(metrics, score_xs):
            obj = sc.get(m)
            if not obj or obj.get('score') is None:
                out.append(f'<text x="{sx}" y="{ry + 35}" text-anchor="end" font-size="14" fill="#4f607d">\u2014</text>')
                continue
            val = obj['score']
            is_best = best.get(m) == val and len(ordered) > 1
            val_fill = '#ffd166' if is_best else '#eef3ff'
            sub = fmt_sub(m, obj)
            pct = pct_of(m, val)
            bx = sx - bar_w
            bw = max(3.0, bar_w * (pct / 100.0))
            out += [
                f'<text x="{sx}" y="{ry + 28}" text-anchor="end" font-size="14.5" font-weight="700" fill="{val_fill}">{val:g}{escape(suf)}</text>',
                f'<text x="{sx}" y="{ry + 45}" text-anchor="end" font-size="10.5" fill="#8fa3c0">{escape(sub)}</text>',
                f'<rect x="{bx}" y="{ry + 53}" width="{bar_w}" height="4" rx="2" fill="#1c2a42"/>',
                f'<rect x="{bx}" y="{ry + 53}" width="{bw:.1f}" height="4" rx="2" fill="{col}"/>',
            ]

    fy = H - 20
    out += [
        f'<text x="28" y="{fy}" font-size="12.5" fill="#8fa3c0">Source: data/runs/*.json \u00b7 Missing results omitted (\u2014), not zero \u00b7 Click interactive dashboard for Pareto Tradeoff Explorer &amp; Head-to-Head Deltas</text>',
        f'<text x="{W-28}" y="{fy}" text-anchor="end" font-size="12.5" fill="#49dfbd">hawgauto.github.io/BenchStack</text>',
        '</g></svg>',
    ]
    return '\n'.join(out)


def nothink_he_svg(runs):
    """Dark-theme Thinking-OFF vs Thinking-ON HumanEval+ 164 parity comparison SVG."""
    items = [r for r in runs if (r.get('ablations') or {}).get('humaneval_plus_nothink', {}).get('score') is not None]
    if not items:
        return ''
    items.sort(key=lambda r: (
        -float(r['ablations']['humaneval_plus_nothink']['score']),
        float(r['ablations']['humaneval_plus_nothink'].get('wall_s') or 1e9),
        r['model_name'],
    ))
    best_nt = max(float(r['ablations']['humaneval_plus_nothink']['score']) for r in items)

    W = 1200
    header_h = 136
    legend_h = 34
    row_h = 74
    footer_h = 52
    H = header_h + legend_h + row_h * len(items) + footer_h

    x_label = 28
    x_bar = 385
    bar_w = 510
    x_val = 910
    x_delta = W - 28

    def pos_x(score):
        # Zoom axis 70%..100% for clear visual resolution while showing true numbers
        clamped = max(70.0, min(100.0, float(score)))
        return x_bar + ((clamped - 70.0) / 30.0) * bar_w

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="nttitle ntdesc">',
        '<title id="nttitle">BenchStack Thinking-OFF vs Thinking-ON HumanEval+ 164 Parity</title>',
        '<desc id="ntdesc">Paired comparison of Qwen4 non-thinking Instruct sampling (thinking=OFF, temp=0.7, top_p=0.8, top_k=20, presence_penalty=1.5) against official Thinking-ON sampling (temp=1.0, effort=high) on HumanEval+ 164.</desc>',
        '<defs><linearGradient id="ntbg" x2="1" y2="1"><stop stop-color="#121a30"/><stop offset="1" stop-color="#090e1b"/></linearGradient></defs>',
        f'<rect width="{W}" height="{H}" rx="20" fill="url(#ntbg)"/>',
        '<g font-family="system-ui,-apple-system,Segoe UI,sans-serif" fill="#eef3ff">',
        '<text x="28" y="38" font-size="12" font-weight="700" fill="#49dfbd" letter-spacing="2.8">HAWGAUTO / SAMPLING PARITY ABLATION</text>',
        '<text x="28" y="82" font-size="34" font-weight="800">HumanEval+ 164 \u2014 Thinking-OFF Parity</text>',
        '<text x="28" y="109" font-size="14" fill="#9fb0ca">Non-Thinking Instruct (thinking=OFF, temp=0.7, top_p=0.8, top_k=20, presence_penalty=1.5) vs. Official Thinking-ON (temp=1.0, effort=high)</text>',
        f'<text x="{W-28}" y="76" text-anchor="end" font-size="15" fill="#9fb0ca">{len(items)} configurations \u00b7 Clean B=1 Solo</text>',
        # Legend & axis header
        f'<rect x="16" y="{header_h}" width="{W-32}" height="{legend_h + row_h * len(items)}" rx="14" fill="#0f1728" stroke="#25344f"/>',
        f'<rect x="28" y="{header_h+11}" width="12" height="12" rx="3" fill="#49dfbd"/>',
        f'<text x="46" y="{header_h+21}" font-size="12" fill="#cbd5e1">Thinking-OFF (0.7 / 0.8 / pp 1.5)</text>',
        f'<rect x="242" y="{header_h+11}" width="12" height="12" rx="3" fill="#a99bff"/>',
        f'<text x="260" y="{header_h+21}" font-size="12" fill="#cbd5e1">Thinking-ON (1.0 / high)</text>',
        f'<text x="{x_delta}" y="{header_h+21}" text-anchor="end" font-size="11.5" font-weight="700" fill="#8fa3c0" letter-spacing="0.6">DELTA &amp; SPEEDUP</text>',
        f'<path d="M16 {header_h + legend_h} H{W-16}" stroke="#25344f"/>',
    ]

    # Gridlines 70, 80, 90, 100
    top_y = header_h + legend_h
    bot_y = top_y + row_h * len(items)
    for tick in (70, 80, 90, 100):
        tx = pos_x(tick)
        out.append(f'<path d="M{tx:.1f} {top_y} V{bot_y}" stroke="#1d2b44" stroke-dasharray="3 4"/>')
        out.append(f'<text x="{tx:.1f}" y="{header_h+21}" text-anchor="middle" font-size="11" fill="#7c90af">{tick}%</text>')

    for idx, r in enumerate(items):
        ry = top_y + idx * row_h
        if idx > 0:
            out.append(f'<path d="M16 {ry} H{W-16}" stroke="#1c2940"/>')
        if idx % 2 == 1:
            out.append(f'<rect x="17" y="{ry+1}" width="{W-34}" height="{row_h-2}" fill="#121d33" opacity="0.5"/>')

        nt = r['ablations']['humaneval_plus_nothink']
        on = (r.get('scores') or {}).get('humaneval_plus') or {}
        nt_s = float(nt['score'])
        on_s = float(on['score']) if on.get('score') is not None else None
        is_best = nt_s == best_nt and len(items) > 1

        mem_txt = f"{r['memory_gib']:g} GiB" if r.get('memory_gib') is not None else ''
        accel_col = '#3fb950' if r.get('accelerator_class') == 'npu' else '#f78166'
        out += [
            f'<circle cx="{x_label+5}" cy="{ry+27}" r="4.5" fill="{accel_col}"/>',
            f'<text x="{x_label+16}" y="{ry+32}" font-size="14.5" font-weight="700" fill="#eef3ff">{escape(r["model_name"])}</text>',
            f'<text x="{x_label+16}" y="{ry+51}" font-size="11.5" fill="#8fa3c0">{escape(r["engine"])} \u00b7 {escape(mem_txt)}</text>',
        ]

        # Thinking-OFF bar (upper)
        nt_w = max(4.0, pos_x(nt_s) - x_bar)
        nt_fill = '#ffd166' if is_best else '#49dfbd'
        nt_wall = f"{nt['wall_s']/60:.1f}m" if nt.get('wall_s') else ''
        out += [
            f'<rect x="{x_bar}" y="{ry+16}" width="{bar_w}" height="14" rx="4" fill="#18243a"/>',
            f'<rect x="{x_bar}" y="{ry+16}" width="{nt_w:.1f}" height="14" rx="4" fill="{nt_fill}"/>',
            f'<text x="{x_val}" y="{ry+28}" font-size="13.5" font-weight="700" fill="{nt_fill}">{nt_s:.2f}%</text>',
            f'<text x="{x_val+64}" y="{ry+28}" font-size="11.5" fill="#9fb0ca">{escape(nt.get("raw",""))} \u00b7 {nt_wall}</text>',
        ]

        # Thinking-ON bar (lower)
        if on_s is not None:
            on_w = max(4.0, pos_x(on_s) - x_bar)
            on_wall = f"{on['wall_s']/60:.1f}m" if on.get('wall_s') else ''
            out += [
                f'<rect x="{x_bar}" y="{ry+40}" width="{bar_w}" height="14" rx="4" fill="#18243a"/>',
                f'<rect x="{x_bar}" y="{ry+40}" width="{on_w:.1f}" height="14" rx="4" fill="#a99bff"/>',
                f'<text x="{x_val}" y="{ry+52}" font-size="13" font-weight="600" fill="#c7c0ff">{on_s:.2f}%</text>',
                f'<text x="{x_val+64}" y="{ry+52}" font-size="11.5" fill="#8fa3c0">{escape(on.get("raw",""))} \u00b7 {on_wall}</text>',
            ]
            d_score = nt_s - on_s
            d_txt = f"{d_score:+.2f}%"
            d_col = '#3fb950' if d_score >= -0.75 else '#ffb86b'
            sp_txt = ''
            if nt.get('wall_s') and on.get('wall_s'):
                sp = float(on['wall_s']) / float(nt['wall_s'])
                sp_txt = f"{sp:.1f}\u00d7 faster"
            out += [
                f'<text x="{x_delta}" y="{ry+31}" text-anchor="end" font-size="14" font-weight="700" fill="{d_col}">{d_txt}</text>',
                f'<text x="{x_delta}" y="{ry+50}" text-anchor="end" font-size="11.5" fill="#49dfbd">{escape(sp_txt)}</text>',
            ]

    fy = H - 19
    out += [
        f'<text x="28" y="{fy}" font-size="12" fill="#8fa3c0">Axis zoomed 70%\u2013100% for clarity \u00b7 Ranked by Thinking-OFF pass@1 then wall time \u00b7 Separate from official Thinking-ON Full Ledger</text>',
        f'<text x="{W-28}" y="{fy}" text-anchor="end" font-size="12" fill="#49dfbd">hawgauto.github.io/BenchStack</text>',
        '</g></svg>',
    ]
    return '\n'.join(out)

CSS = """
body { background: radial-gradient(ellipse at 15% 0%, #1a2543 0, transparent 45%), #090e19; }
.wrap { max-width: 1560px; padding-top: 48px; }
header { align-items: center; padding-bottom: 32px; }
h1 { font-size: clamp(36px, 6vw, 64px); letter-spacing: -.055em; }
h1::before { content: 'HAWGAUTO / LOCAL AI OBSERVATORY'; display: block; font-size: 11px; letter-spacing: .24em; color: #49dfbd; margin-bottom: 14px; }
.sub { max-width: 720px; line-height: 1.7; }
.stats { display: grid; grid-template-columns: repeat(4,1fr); gap: 16px; margin: 24px 0; }
.stat { border: 1px solid #2b3853; border-radius: 16px; padding: 18px 22px; background: linear-gradient(125deg,#1b2840,#121826); }
.stat strong { display: block; font-size: 32px; letter-spacing: -.03em; color: #eef3ff; }
.stat span { font-size: 11px; color: #8fa3c0; text-transform: uppercase; letter-spacing: .12em; }
.section-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin: 40px 0 12px; }
h2 { font-size: 23px; letter-spacing: -.025em; margin: 0; }
.chart-copy { color: #9fb0ca; font-size: 13px; line-height: 1.55; margin: 0 0 12px; }
.notice { padding: 12px 16px; border: 1px solid #2b3853; border-left: 3px solid #49dfbd; border-radius: 10px; background: #101725; color: #b6c5dc; font-size: 13px; line-height: 1.55; margin-bottom: 18px; }
.pill-bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.pill-btn { padding: 7px 13px; border-radius: 999px; font-size: 12.5px; font-weight: 600; background: #101726; border: 1px solid #2b3853; color: #b6c5dc; transition: border-color .15s, background .15s, color .15s; }
.pill-btn:hover { border-color: #64b5ff; color: #eef3ff; }
.pill-btn.active { background: #182b45; border-color: #49dfbd; color: #eef3ff; box-shadow: 0 0 0 1px rgba(73,223,189,.25); }
.toggle-chip { display: inline-flex; align-items: center; gap: 6px; padding: 6px 11px; border-radius: 999px; border: 1px solid #2b3853; background: #101726; color: #b6c5dc; font-size: 12px; cursor: pointer; user-select: none; }
.toggle-chip input { margin: 0; padding: 0; accent-color: #49dfbd; }
.tradeoff-layout { display: grid; grid-template-columns: minmax(0, 1.85fr) minmax(290px, 1fr); gap: 18px; align-items: stretch; }
.tradeoff-card { padding: 22px; border: 1px solid #2b3853; border-radius: 18px; background: linear-gradient(145deg,#172136,#0f1624); min-width: 0; }
.tradeoff-svg-wrap { width: 100%; overflow: hidden; border-radius: 12px; background: #0c1220; border: 1px solid #202d45; }
.tradeoff-svg-wrap svg { display: block; width: 100%; height: auto; }
.scatter-pt { cursor: pointer; }
.scatter-pt:hover .pt-halo { opacity: 0.42; }
.tradeoff-legend { display: flex; flex-wrap: wrap; gap: 14px; align-items: center; margin-top: 12px; font-size: 12px; color: #9fb0ca; }
.legend-item { display: inline-flex; align-items: center; gap: 6px; }
.omitted-note { margin-top: 10px; font-size: 12px; color: #8fa3c0; }
.inspector { padding: 20px; border: 1px solid #2b3853; border-radius: 18px; background: linear-gradient(155deg,#151f33,#0e1421); display: flex; flex-direction: column; gap: 12px; min-width: 0; }
.inspector-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }
.inspector h3 { margin: 0; font-size: 16px; color: #eef3ff; line-height: 1.35; }
.inspector-sub { font-size: 12px; color: #9fb0ca; margin-top: 3px; }
.pareto-pill { display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; letter-spacing: .02em; white-space: nowrap; }
.pareto-pill.on { background: rgba(73,223,189,.16); color: #49dfbd; border: 1px solid rgba(73,223,189,.4); }
.pareto-pill.off { background: rgba(159,176,202,.12); color: #9fb0ca; border: 1px solid rgba(159,176,202,.28); }
.kv-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; }
.kv-box { padding: 9px 11px; border-radius: 10px; background: #0c1220; border: 1px solid #202d45; }
.kv-box span { display: block; font-size: 10.5px; color: #8fa3c0; text-transform: uppercase; letter-spacing: .08em; }
.kv-box strong { display: block; font-size: 15px; color: #eef3ff; margin-top: 2px; font-variant-numeric: tabular-nums; }
.mini-scores { display: grid; grid-template-columns: repeat(2, 1fr); gap: 6px; }
.mini-score { display: flex; justify-content: space-between; align-items: baseline; gap: 6px; padding: 6px 9px; border-radius: 8px; background: rgba(12,18,32,.8); border: 1px solid #1d283d; font-size: 12px; }
.mini-score.active-suite { border-color: #49dfbd; background: rgba(73,223,189,.08); }
.mini-score span { color: #9fb0ca; }
.mini-score strong { color: #eef3ff; font-variant-numeric: tabular-nums; }
.correction-box { padding: 9px 11px; border-radius: 9px; background: rgba(73,223,189,.08); border: 1px solid rgba(73,223,189,.3); font-size: 11.5px; color: #c7ece3; line-height: 1.45; }
.chart-grid { display: grid; grid-template-columns: repeat(2,1fr); gap: 20px; }
.chart-card { padding: 24px; border: 1px solid #2b3853; border-radius: 18px; background: linear-gradient(145deg,#172136,#101725); min-width: 0; }
.chart-card h3 { margin: 0 0 4px; font-size: 18px; }
.chart-card.wide { grid-column: 1 / -1; }
.chart-plot { display: grid; grid-template-columns: minmax(0,min(38%,16rem)) minmax(0,1fr) max-content; column-gap: clamp(6px,1vw,14px); }
.chart-row { grid-column: 1 / -1; display: grid; grid-template-columns: subgrid; align-items: center; margin-top: 18px; cursor: pointer; border-radius: 8px; padding: 3px 4px; margin-left: -4px; margin-right: -4px; transition: background .12s; }
.chart-row:hover, .chart-row.selected { background: rgba(100,181,255,.09); }
.chart-label { overflow-wrap: anywhere; font-size: 13px; }
.chart-value { text-align: right; white-space: nowrap; font-size: 13px; font-variant-numeric: tabular-nums; }
.row-meta { grid-column: 2 / -1; margin-top: 4px; color: #8fa3c0; font-size: 11.5px; overflow-wrap: anywhere; }
.track { position: relative; height: 11px; border-radius: 99px; background: #222d44; overflow: hidden; }
.bar { position: absolute; top: 0; bottom: 0; border-radius: 99px; }
.zero { position: absolute; top: 0; bottom: 0; width: 2px; background: #607294; }
.axis { grid-column: 2; display: flex; justify-content: space-between; font-size: 11px; color: #8fa3c0; margin-top: 10px; }
.empty { grid-column: 1 / -1; padding: 24px 0; color: #8fa3c0; font-size: 13px; }
.table-controls { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 12px; }
.baseline-picker { display: inline-flex; align-items: center; gap: 8px; font-size: 12.5px; color: #9fb0ca; }
.baseline-picker.hidden { display: none; }
.dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 7px; vertical-align: middle; }
.dot.npu { border-radius: 2px; transform: rotate(45deg); }
.delta-pos { color: #49dfbd; font-weight: 700; }
.delta-neg { color: #f78166; font-weight: 700; }
.delta-zero { color: #8fa3c0; }
.base-tag { display: inline-block; margin-left: 6px; padding: 1px 6px; border-radius: 5px; font-size: 10px; font-weight: 700; background: rgba(100,181,255,.18); color: #8bc8ff; border: 1px solid rgba(100,181,255,.4); vertical-align: middle; }
.rank-tag { display: inline-block; margin-left: 5px; padding: 1px 6px; border-radius: 5px; font-size: 10.5px; font-weight: 700; background: rgba(159,176,202,.13); color: #b6c5dc; }
.rank-tag.r1 { background: rgba(227,179,65,.2); color: #e3b341; }
.heat-cell { position: relative; }
.heat-bar { display: block; height: 3px; border-radius: 99px; margin-top: 4px; background: #222d44; overflow: hidden; }
.heat-fill { display: block; height: 100%; border-radius: 99px; }
tr.baseline-row td { background: rgba(100,181,255,.08); }
.note-card, .table-wrap { border-color: #2b3853; border-radius: 16px; }
a { color: #8bc8ff; }
@media (max-width: 1080px) {
  .tradeoff-layout { grid-template-columns: 1fr; }
}
@media (max-width: 880px) {
  .stats { grid-template-columns: repeat(2,1fr); }
  .chart-grid { grid-template-columns: 1fr; }
}
@media (max-width: 520px) {
  .stats { grid-template-columns: 1fr; }
  .chart-plot { grid-template-columns: minmax(0,1fr) max-content; }
  .chart-label { grid-column: 1 / -1; margin-bottom: 5px; }
  .row-meta, .axis { grid-column: 1 / -1; }
}
"""

SECTION = """
<div class="stats" id="stats" aria-live="polite"></div>

<div class="section-head">
  <h2>Tradeoff explorer</h2>
  <div class="pill-bar">
    <button class="pill-btn active" data-plot="size_quality">Size vs Quality</button>
    <button class="pill-btn" data-plot="speed_quality">Speed vs Quality</button>
    <button class="pill-btn" data-plot="speed_size">Speed vs Size</button>
    <label style="margin-left:6px">Suite <select id="chartMetric" aria-label="Chart benchmark"></select></label>
    <label class="toggle-chip"><input id="togglePareto" type="checkbox" checked /> Pareto frontier</label>
    <label class="toggle-chip"><input id="toggleLogX" type="checkbox" /> Log X</label>
  </div>
</div>
<p class="chart-copy" id="tradeoffCopy">Compare active memory footprint, suite wall time, and benchmark score directly. Click any point to inspect its full scorecard.</p>
<div class="notice">Compare conditions, not just coordinates or bar lengths. Solo and batched/co-generation runs coexist here; judges and quantization differ. Wall time is full-suite elapsed time, not decode throughput or an isolated engine speedup. TB2.1 Halogen uses 4/7 scored (4/8 raw); other scored runs use /8. Missing results are never plotted as zero.</div>

<div class="tradeoff-layout">
  <section class="tradeoff-card">
    <div class="tradeoff-svg-wrap" id="tradeoffPlot"></div>
    <div class="tradeoff-legend">
      <span class="legend-item"><svg width="12" height="12"><circle cx="6" cy="6" r="5" fill="#a99bff"/></svg> GPU</span>
      <span class="legend-item"><svg width="12" height="12"><path d="M6 1 L11 6 L6 11 L1 6 Z" fill="#49dfbd"/></svg> Zero-GPU NPU</span>
      <span class="legend-item"><svg width="12" height="12"><circle cx="6" cy="6" r="4.5" fill="#9fb0ca"/></svg> B=1 Solo</span>
      <span class="legend-item"><svg width="12" height="12"><circle cx="6" cy="6" r="4.5" fill="#0c1220" stroke="#9fb0ca" stroke-width="2.2"/></svg> Batched / Co-gen</span>
      <span class="legend-item"><svg width="24" height="10"><line x1="0" y1="5" x2="24" y2="5" stroke="#49dfbd" stroke-width="2" stroke-dasharray="4 3"/></svg> Pareto frontier</span>
    </div>
    <div class="omitted-note" id="tradeoffOmitted"></div>
  </section>
  <aside class="inspector" id="tradeoffInspector" aria-live="polite"></aside>
</div>

<div class="section-head">
  <h2>The benchmark atlas</h2>
  <div class="pill-bar" id="atlasSuitePills" aria-label="Switch benchmark suite"></div>
</div>
<p class="chart-copy" style="margin-top:-4px">Ranked bars synced to the active suite &amp; filters · click any suite pill to switch, or click any bar to inspect</p>
<div class="chart-grid">
 <section class="chart-card"><h3 id="scoreHeading">Benchmark score</h3><div class="chart-copy" id="scoreDefinition"></div><div class="chart-plot" id="scoreChart"></div></section>
 <section class="chart-card"><h3>Time to complete the suite</h3><div class="chart-copy">Recorded wall-clock minutes · lower is better · mixed workload conditions</div><div class="chart-plot" id="wallChart"></div></section>
 <section class="chart-card wide"><h3>Memory footprint</h3><div class="chart-copy">Active memory in GiB as recorded for each configuration: VRAM + GTT in use for GPU runs, host RAM for NPU runs. Not a uniform peak-RSS measurement — fixed pools and runtime allocations differ; missing values omitted.</div><div class="chart-plot" id="memoryChart"></div></section>
</div>

<div class="section-head">
  <h2>Interactive comparison table</h2>
  <div class="pill-bar">
    <button class="pill-btn active" data-table-mode="ledger">Full Ledger</button>
    <button class="pill-btn" data-table-mode="delta">Head-to-Head Delta</button>
    <button class="pill-btn" data-table-mode="efficiency">Efficiency &amp; Ranks</button>
  </div>
</div>
<div class="table-controls">
  <span class="chart-copy" id="tableModeHint" style="margin:0">Click any column header to sort · gold = highest displayed score, not matched-condition winner</span>
  <label class="baseline-picker hidden" id="baselineWrap">Baseline run <select id="baselineSelect" aria-label="Delta baseline run"></select></label>
</div>
"""

JS = r"""
const COLORS = ['#a99bff','#49dfbd','#64b5ff','#ffb86b','#f582ae','#d7dd80'];
const colorOf = r => COLORS[DATA.runs.findIndex(x => x.run_id === r.run_id) % COLORS.length];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmtMem = m => m == null ? '—' : `${Number(m)} GiB`;
const fmtCtx = c => !c ? '—' : (c >= 1048576 ? `${Math.round(c/1048576)}M` : `${Math.round(c/1024)}K`);
const fmtMin = s => s == null ? '—' : `${(s/60).toFixed(1)}m`;
const labelOf = r => {
 if (r.memory_gib == null) return r.model_name;
 const mem = `${Number(r.memory_gib)} GiB`, cut = r.model_name.lastIndexOf(')');
 return (r.model_name.includes('(') && cut > 0)
   ? `${r.model_name.slice(0,cut)} \u00b7 ${mem})`
   : `${r.model_name} (${mem})`;
};
const shortLabel = r => {
 const mem = r.memory_gib != null ? `${Number(r.memory_gib)}G` : '';
 const idx = r.model_name.indexOf(' (');
 if (idx > 0 && r.model_name.endsWith(')')) {
   const base = r.model_name.slice(0, idx).replace('Qwen4-35B-A3B','Qwen4').replace('ERNIE-5.5-Flash','ERNIE-5.5').replace('Qwen3.8-Flash-Next','Qwen3.8');
   const cfg = r.model_name.slice(idx + 2, -1).replace('CiruHaloUltra Q8_0','CiruHalo Q8');
   return mem ? `${base} ${cfg} (${mem})` : `${base} ${cfg}`;
 }
 return mem ? `${r.model_name} (${mem})` : r.model_name;
};

let curPlot = 'size_quality';
let showPareto = true;
let logX = false;
let curTableMode = 'ledger';
let baselineRunId = '';
let selectedRunId = '';

const chartSelect = document.getElementById('chartMetric');
chartSelect.innerHTML = DATA.benchmarks.map(b => `<option value="${esc(b.id)}">${esc(b.name)}</option>`).join('');
chartSelect.value = 'hermes20';
chartSelect.onchange = render;

function selectSuite(id) {
 chartSelect.value = id;
 render();
}

function renderSuitePills(activeId) {
 const wrap = document.getElementById('atlasSuitePills');
 if (!wrap) return;
 wrap.innerHTML = DATA.benchmarks.map(b => {
   const label = b.name.replace(' Standard-69','').replace(' 164','').replace(' 600','').replace(' 100','').replace('AA-AgentPerf-Local','AgentPerf');
   return `<button class="pill-btn${b.id === activeId ? ' active' : ''}" data-suite-pill="${esc(b.id)}" onclick="selectSuite('${esc(b.id)}')">${esc(label)}</button>`;
 }).join('');
}

const paretoBox = document.getElementById('togglePareto');
if (paretoBox) paretoBox.onchange = () => { showPareto = !!paretoBox.checked; render(); };
const logXBox = document.getElementById('toggleLogX');
if (logXBox) logXBox.onchange = () => { logX = !!logXBox.checked; render(); };

const baselineSelect = document.getElementById('baselineSelect');
if (baselineSelect) baselineSelect.onchange = () => { baselineRunId = baselineSelect.value; render(); };

document.querySelectorAll('[data-plot]').forEach(btn => btn.onclick = () => {
 document.querySelectorAll('[data-plot]').forEach(b => b.classList && b.classList.remove('active'));
 if (btn.classList) btn.classList.add('active');
 curPlot = btn.dataset.plot;
 render();
});
document.querySelectorAll('[data-table-mode]').forEach(btn => btn.onclick = () => {
 document.querySelectorAll('[data-table-mode]').forEach(b => b.classList && b.classList.remove('active'));
 if (btn.classList) btn.classList.add('active');
 curTableMode = btn.dataset.tableMode;
 render();
});

function selectRun(runId) {
 selectedRunId = runId || '';
 render();
}

function isSolo(r) {
 return String(r.concurrency_mode || '').includes('B=1 Solo');
}

function computePareto(pts, xLowerBetter, yHigherBetter) {
 const front = [];
 const domBy = new Map();
 for (const p of pts) {
   let dominator = null;
   for (const q of pts) {
     if (q.r.run_id === p.r.run_id) continue;
     const xBetterOrEq = xLowerBetter ? q.x <= p.x : q.x >= p.x;
     const xStrict = xLowerBetter ? q.x < p.x : q.x > p.x;
     const yBetterOrEq = yHigherBetter ? q.y >= p.y : q.y <= p.y;
     const yStrict = yHigherBetter ? q.y > p.y : q.y < p.y;
     if (xBetterOrEq && yBetterOrEq && (xStrict || yStrict)) {
       dominator = q.r;
       break;
     }
   }
   if (!dominator) front.push(p);
   else domBy.set(p.r.run_id, dominator);
 }
 front.sort((a, b) => a.x - b.x || (yHigherBetter ? b.y - a.y : a.y - b.y));
 return { front, frontIds: new Set(front.map(p => p.r.run_id)), domBy };
}

function niceTicks(lo, hi, count, isLog) {
 if (isLog) {
   const base = [1,2,3,5,10,15,20,30,50,75,100,150,200,300,500];
   const t = base.filter(v => v >= lo * 0.98 && v <= hi * 1.02);
   return t.length >= 2 ? t : [Number(lo.toFixed(1)), Number(Math.sqrt(lo*hi).toFixed(1)), Number(hi.toFixed(1))];
 }
 const span = Math.max(1e-6, hi - lo);
 const raw = span / Math.max(1, count - 1);
 const mag = Math.pow(10, Math.floor(Math.log10(raw)));
 const step = [1, 2, 2.5, 5, 10].map(m => m * mag).find(s => s >= raw) || raw;
 const start = Math.ceil(lo / step) * step;
 const out = [];
 for (let v = start; v <= hi + step * 0.01; v += step) out.push(Number(v.toFixed(4)));
 return out.length >= 2 ? out : [Number(lo.toFixed(2)), Number(hi.toFixed(2))];
}

function renderTradeoff(rows, key, meta) {
 const plotNode = document.getElementById('tradeoffPlot');
 const omitNode = document.getElementById('tradeoffOmitted');
 const copyNode = document.getElementById('tradeoffCopy');
 const inspNode = document.getElementById('tradeoffInspector');
 if (!plotNode) return { frontCount: 0 };

 const scoreUnit = meta.unit === '/ 100' ? 'pts' : meta.unit;
 let cfg;
 if (curPlot === 'size_quality') {
   cfg = {
     title: `Model + PLE Mem vs ${meta.name}`,
     copy: `Size vs Quality for ${meta.name}: upper-left is better (higher score in less active memory).`,
     xLabel: 'Model + PLE Mem (GiB) · smaller ←',
     yLabel: `${meta.name} (${scoreUnit}) · higher ↑`,
     xUnit: 'GiB', yUnit: scoreUnit,
     xLower: true, yHigher: true,
     cornerText: '★ Better: smaller & smarter', cornerPos: 'tl',
     extract: r => (r.memory_gib != null && r.scores?.[key]?.score != null)
       ? { r, x: Number(r.memory_gib), y: Number(r.scores[key].score) } : null
   };
 } else if (curPlot === 'speed_quality') {
   cfg = {
     title: `Suite Wall Time vs ${meta.name}`,
     copy: `Speed vs Quality for ${meta.name}: upper-left is better (higher score in less full-suite wall time). Note: solo B=1 and batched runs share this axis — check marker fill.`,
     xLabel: 'Suite Wall Time (min) · faster ←',
     yLabel: `${meta.name} (${scoreUnit}) · higher ↑`,
     xUnit: 'min', yUnit: scoreUnit,
     xLower: true, yHigher: true,
     cornerText: '★ Better: faster & smarter', cornerPos: 'tl',
     extract: r => (r.scores?.[key]?.wall_s != null && r.scores?.[key]?.score != null)
       ? { r, x: Number((r.scores[key].wall_s / 60).toFixed(2)), y: Number(r.scores[key].score) } : null
   };
 } else {
   cfg = {
     title: `Model + PLE Mem vs ${meta.name} Wall Time`,
     copy: `Speed vs Size for ${meta.name}: lower-left is better (smaller footprint and faster suite completion).`,
     xLabel: 'Model + PLE Mem (GiB) · smaller ←',
     yLabel: 'Suite Wall Time (min) · faster ↓',
     xUnit: 'GiB', yUnit: 'min',
     xLower: true, yHigher: false,
     cornerText: '★ Better: smaller & faster', cornerPos: 'bl',
     extract: r => (r.memory_gib != null && r.scores?.[key]?.wall_s != null)
       ? { r, x: Number(r.memory_gib), y: Number((r.scores[key].wall_s / 60).toFixed(2)) } : null
   };
 }
 if (copyNode) copyNode.textContent = cfg.copy;

 const pts = [];
 const omitted = [];
 for (const r of rows) {
   const pt = cfg.extract(r);
   if (pt) pts.push(pt);
   else omitted.push(r.model_name);
 }
 if (omitNode) {
   omitNode.textContent = omitted.length
     ? `Omitted from this 2D view (missing axis value, never plotted as zero): ${omitted.join(' · ')}`
     : 'All visible configurations plotted on both axes.';
 }

 if (!pts.length) {
   plotNode.innerHTML = `<div class="empty" style="padding:48px 20px;text-align:center">No visible configurations have both ${esc(cfg.xUnit)} and ${esc(cfg.yUnit)} recorded for ${esc(meta.name)}.</div>`;
   if (inspNode) inspNode.innerHTML = '<div class="empty">Select a suite or filter with plotted runs to inspect details.</div>';
   return { frontCount: 0 };
 }

 const { front, frontIds, domBy } = computePareto(pts, cfg.xLower, cfg.yHigher);
 const W = 820, H = 390, ML = 68, MR = 34, MT = 34, MB = 54;
 const PW = W - ML - MR, PH = H - MT - MB;

 const useLog = logX && pts.every(p => p.x > 0);
 const xs = pts.map(p => p.x), ys = pts.map(p => p.y);
 let xMin = Math.min(...xs), xMax = Math.max(...xs);
 let yMin = Math.min(...ys), yMax = Math.max(...ys);

 if (useLog) {
   xMin = Math.max(0.5, xMin * 0.72);
   xMax = xMax * 1.32;
 } else {
   const xSpan = Math.max(5, xMax - xMin);
   xMin = Math.max(0, xMin - xSpan * 0.14);
   xMax = xMax + xSpan * 0.16;
 }
 const ySpan = Math.max(cfg.yUnit === 'min' ? 5 : 8, yMax - yMin);
 if (cfg.yUnit === 'min') {
   yMin = Math.max(0, yMin - ySpan * 0.16);
   yMax = yMax + ySpan * 0.18;
 } else if (key === 'aa_omniscience') {
   yMin = Math.max(-100, yMin - ySpan * 0.18);
   yMax = Math.min(100, yMax + ySpan * 0.18);
 } else {
   yMin = Math.max(0, yMin - ySpan * 0.18);
   yMax = Math.min(key === 'agentperf' ? yMax * 1.18 : 102, yMax + ySpan * 0.16);
 }
 if (xMax <= xMin) xMax = xMin + 10;
 if (yMax <= yMin) yMax = yMin + 10;

 const sx = v => useLog
   ? ML + (Math.log10(v) - Math.log10(xMin)) / (Math.log10(xMax) - Math.log10(xMin)) * PW
   : ML + (v - xMin) / (xMax - xMin) * PW;
 const sy = v => MT + PH - (v - yMin) / (yMax - yMin) * PH;

 const xTicks = niceTicks(xMin, xMax, 6, useLog);
 const yTicks = niceTicks(yMin, yMax, 5, false);

 if (!pts.some(p => p.r.run_id === selectedRunId)) selectedRunId = front[0].r.run_id;

 const placed = pts.map(p => {
   const px = sx(p.x), py = sy(p.y);
   const txt = shortLabel(p.r);
   const flipLeft = px > W - MR - 175;
   return { p, px, py, txt, flipLeft, lx: flipLeft ? px - 13 : px + 13, ly: py + 4 };
 }).sort((a, b) => a.ly - b.ly);

 for (let pass = 0; pass < 3; pass++) {
   for (let i = 1; i < placed.length; i++) {
     const prev = placed[i - 1], cur = placed[i];
     if (Math.abs(cur.px - prev.px) < 170 && Math.abs(cur.ly - prev.ly) < 17) {
       cur.ly = prev.ly + 17;
     }
   }
 }
 for (const item of placed) {
   item.ly = Math.max(MT + 16, Math.min(MT + PH - 8, item.ly));
 }

 const svgParts = [
   `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(cfg.title)}" data-plot-mode="${esc(curPlot)}" data-suite="${esc(key)}">`,
   `<rect x="${ML}" y="${MT}" width="${PW}" height="${PH}" rx="8" fill="#0d1424" stroke="#22304a"/>`
 ];

 for (const t of xTicks) {
   const gx = sx(t);
   if (gx < ML - 1 || gx > ML + PW + 1) continue;
   svgParts.push(`<line x1="${gx.toFixed(1)}" y1="${MT}" x2="${gx.toFixed(1)}" y2="${MT+PH}" stroke="#1c273d" stroke-width="1"/>`);
   svgParts.push(`<text x="${gx.toFixed(1)}" y="${MT+PH+18}" text-anchor="middle" font-size="11.5" fill="#8fa3c0">${t}</text>`);
 }
 for (const t of yTicks) {
   const gy = sy(t);
   if (gy < MT - 1 || gy > MT + PH + 1) continue;
   const isZero = t === 0 && yMin < 0;
   svgParts.push(`<line x1="${ML}" y1="${gy.toFixed(1)}" x2="${ML+PW}" y2="${gy.toFixed(1)}" stroke="${isZero ? '#56698c' : '#1c273d'}" stroke-width="${isZero ? 1.5 : 1}"/>`);
   svgParts.push(`<text x="${ML-10}" y="${(gy+4).toFixed(1)}" text-anchor="end" font-size="11.5" fill="#8fa3c0">${t}</text>`);
 }

 svgParts.push(`<text x="${ML + PW/2}" y="${H-12}" text-anchor="middle" font-size="12.5" font-weight="600" fill="#b6c5dc">${esc(cfg.xLabel)}${useLog ? ' (log)' : ''}</text>`);
 svgParts.push(`<text x="18" y="${MT + PH/2}" text-anchor="middle" font-size="12.5" font-weight="600" fill="#b6c5dc" transform="rotate(-90 18 ${MT+PH/2})">${esc(cfg.yLabel)}</text>`);
 const cyPill = cfg.cornerPos === 'tl' ? MT + 18 : MT + PH - 10;
 svgParts.push(`<text x="${ML+12}" y="${cyPill}" font-size="11.5" font-weight="600" fill="#49dfbd" opacity="0.9">${esc(cfg.cornerText)}</text>`);

 if (showPareto && front.length >= 2) {
   const d = front.map((p, idx) => `${idx ? 'L' : 'M'}${sx(p.x).toFixed(1)} ${sy(p.y).toFixed(1)}`).join(' ');
   svgParts.push(`<path class="pareto-line" d="${d}" fill="none" stroke="#49dfbd" stroke-width="2.2" stroke-dasharray="6 4" opacity="0.85"/>`);
 }

 for (const item of placed) {
   const { p, px, py, txt, flipLeft, lx, ly } = item;
   const col = colorOf(p.r);
   const onFront = frontIds.has(p.r.run_id);
   const isSel = p.r.run_id === selectedRunId;
   const solo = isSolo(p.r);
   const npu = p.r.accelerator_class === 'npu';
   const fill = solo ? col : '#0d1424';
   const stroke = solo ? '#0d1424' : col;
   const sw = solo ? 1.8 : 3;

   if (Math.abs(ly - (py + 4)) > 10) {
     svgParts.push(`<line x1="${px.toFixed(1)}" y1="${py.toFixed(1)}" x2="${(flipLeft ? lx + 3 : lx - 3).toFixed(1)}" y2="${(ly - 3).toFixed(1)}" stroke="#3b4d70" stroke-width="1"/>`);
   }

   svgParts.push(`<g class="scatter-pt${onFront ? ' pareto-pt' : ''}${isSel ? ' selected-pt' : ''}" data-run="${esc(p.r.run_id)}" data-x="${p.x}" data-y="${p.y}" data-pareto="${onFront ? '1' : '0'}" onclick="selectRun('${esc(p.r.run_id)}')">`);
   if (showPareto && onFront) {
     svgParts.push(`<circle class="pt-halo" cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="${isSel ? 15 : 12.5}" fill="${col}" opacity="${isSel ? 0.3 : 0.16}"/>`);
   } else if (isSel) {
     svgParts.push(`<circle class="pt-halo" cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="14" fill="${col}" opacity="0.24"/>`);
   }
   if (npu) {
     const r = isSel ? 9.5 : 8;
     svgParts.push(`<path d="M${px.toFixed(1)} ${(py-r).toFixed(1)} L${(px+r).toFixed(1)} ${py.toFixed(1)} L${px.toFixed(1)} ${(py+r).toFixed(1)} L${(px-r).toFixed(1)} ${py.toFixed(1)} Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`);
   } else {
     svgParts.push(`<circle cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="${isSel ? 8.5 : 7}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`);
   }
   svgParts.push(`<text x="${lx.toFixed(1)}" y="${ly.toFixed(1)}" text-anchor="${flipLeft ? 'end' : 'start'}" font-size="12" font-weight="${isSel ? '700' : '500'}" fill="${isSel ? '#ffffff' : '#d5e0f2'}">${esc(txt)}</text>`);
   svgParts.push(`<title>${esc(labelOf(p.r))} · ${p.x} ${esc(cfg.xUnit)} · ${p.y} ${esc(cfg.yUnit)}</title></g>`);
 }
 svgParts.push('</svg>');
 plotNode.innerHTML = svgParts.join('');

 if (inspNode) {
   const selPt = pts.find(p => p.r.run_id === selectedRunId) || front[0];
   const r = selPt.r;
   const onFront = frontIds.has(r.run_id);
   const dom = domBy.get(r.run_id);
   const suiteCells = DATA.benchmarks.filter(b => b.id !== 'agentperf' || r.scores?.agentperf?.score != null).map(b => {
     const s = r.scores?.[b.id];
     const val = s && s.score != null ? `${s.score}${b.unit === '%' ? '%' : ''}` : '—';
     const wall = s?.wall_s ? ` · ${fmtMin(s.wall_s)}` : '';
     return `<div class="mini-score${b.id === key ? ' active-suite' : ''}"><span>${esc(b.name.replace(' Standard-69','').replace(' 164','').replace(' 600','').replace(' 100',''))}</span><strong>${esc(val)}${esc(wall)}</strong></div>`;
   }).join('');
   const corr = r.scores?.tb21_s01?.correction;
   const corrHtml = corr ? `<div class="correction-box"><strong>TB2.1 Audit Correction (${esc(corr.date)}):</strong> ${esc(corr.recorded_raw)} → ${esc(r.scores.tb21_s01.raw)} (${esc(corr.task)}). ${esc(corr.cause)}.</div>` : '';
   inspNode.innerHTML = `
     <div class="inspector-head">
       <div>
         <h3><span class="dot ${r.accelerator_class}" style="background:${colorOf(r)}"></span>${esc(r.model_name)}</h3>
         <div class="inspector-sub">${esc(r.engine)} · ${esc(r.quantization)}</div>
       </div>
       <span class="pareto-pill ${onFront ? 'on' : 'off'}">${onFront ? '★ Pareto Optimal' : 'Dominated'}</span>
     </div>
     <div class="kv-grid">
       <div class="kv-box"><span>Model + PLE Mem</span><strong>${esc(fmtMem(r.memory_gib))}</strong></div>
       <div class="kv-box"><span>${esc(meta.name)}</span><strong>${r.scores?.[key]?.score != null ? esc(r.scores[key].score) + (meta.unit === '%' ? '%' : '') : '—'}</strong></div>
       <div class="kv-box"><span>Suite Wall Time</span><strong>${esc(fmtMin(r.scores?.[key]?.wall_s))}</strong></div>
       <div class="kv-box"><span>Mode · Context</span><strong>${esc(r.accelerator_class.toUpperCase())} · ${esc(fmtCtx(r.context_len))}</strong></div>
     </div>
     <div class="inspector-sub">${onFront
       ? 'Not dominated by any visible configuration on this plot.'
       : `Dominated on this plot by <strong>${esc(labelOf(dom))}</strong>.`} · ${esc(r.concurrency_mode)}</div>
     <div class="mini-scores">${suiteCells}</div>
     ${corrHtml}
   `;
 }
 return { frontCount: front.length };
}

function chartRows(target, items, low, high, unit) {
 const node = document.getElementById(target);
 if (!items.length) { node.innerHTML = '<div class="empty">No recorded values for this selection.</div>'; return; }
 const pos = v => (v-low)/(high-low)*100;
 node.innerHTML = items.map(({r,value,detail}) => {
   const start = Math.min(pos(0),pos(value)), width = Math.abs(pos(value)-pos(0));
   const sel = r.run_id === selectedRunId ? ' selected' : '';
   return `<div class="chart-row${sel}" data-run="${esc(r.run_id)}" data-value="${value}" onclick="selectRun('${esc(r.run_id)}')">
    <span class="chart-label">${esc(labelOf(r))}</span>
    <div class="track" title="${esc(r.run_id)}: ${esc(value)} ${unit}"><i class="zero" style="left:${pos(0)}%"></i><i class="bar" style="left:${start}%;width:${width}%;background:${colorOf(r)}"></i></div>
    <strong class="chart-value" style="color:${colorOf(r)}">${esc(value)} ${unit}</strong>
    <div class="row-meta">${esc(detail)}</div></div>`;
 }).join('') + `<div class="axis"><span>${low} ${unit}</span><span>${high} ${unit}</span></div>`;
}

function renderCharts(rows) {
 const key = chartSelect.value, meta = DATA.benchmarks.find(b => b.id === key);
 renderSuitePills(key);
 const coverage = rows.reduce((n,r) => n + DATA.benchmarks.filter(b => r.scores?.[b.id]?.score != null).length,0);
 const { frontCount } = renderTradeoff(rows, key, meta);
 document.getElementById('stats').innerHTML =
   `<div class="stat"><strong>${rows.length}</strong><span>visible configurations</span></div>` +
   `<div class="stat"><strong>${coverage}</strong><span>recorded suite scores</span></div>` +
   `<div class="stat"><strong>${new Set(rows.map(r=>r.model_family)).size}</strong><span>model families</span></div>` +
   `<div class="stat"><strong>${frontCount}</strong><span>Pareto-optimal (active plot)</span></div>`;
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

function fmtDelta(diff, suf, lowerBetter) {
 if (Math.abs(diff) < 0.005) return `<span class="delta-zero">0${suf}</span>`;
 const good = lowerBetter ? diff < 0 : diff > 0;
 const sign = diff > 0 ? '+' : '';
 const txt = `${sign}${Number(diff.toFixed(2))}${suf}`;
 return `<span class="${good ? 'delta-pos' : 'delta-neg'}">${txt}</span>`;
}

function renderInteractiveTable(rows) {
 const thead = document.querySelector('#lbTable thead');
 const tbody = document.querySelector('#lbTable tbody');
 const hint = document.getElementById('tableModeHint');
 const baseWrap = document.getElementById('baselineWrap');
 const baseSel = document.getElementById('baselineSelect');

 if (baseWrap && baseWrap.classList) {
   if (curTableMode === 'delta') baseWrap.classList.remove('hidden');
   else baseWrap.classList.add('hidden');
 }

 if (!rows.length) {
   tbody.innerHTML = '';
   return;
 }

 const key = chartSelect.value;
 const meta = DATA.benchmarks.find(b => b.id === key);

 if (!rows.some(r => r.run_id === baselineRunId)) baselineRunId = rows[0].run_id;
 if (baseSel) {
   baseSel.innerHTML = rows.map(r => `<option value="${esc(r.run_id)}"${r.run_id === baselineRunId ? ' selected' : ''}>${esc(labelOf(r))}</option>`).join('');
   baseSel.value = baselineRunId;
 }

 const best = {};
 for (const m of METRICS) {
   const vals = rows.map(r => valOf(r, m)).filter(v => v !== null);
   if (vals.length) best[m] = Math.max(...vals);
 }

 if (curTableMode === 'efficiency') {
   if (hint) hint.textContent = `Efficiency & per-suite rankings for ${meta.name} · Score / 10 GiB omitted for signed negative-scale suites`;
   const scoreRanks = new Map();
   const wallRanks = new Map();
   rows.filter(r => r.scores?.[key]?.score != null).sort((a,b) => b.scores[key].score - a.scores[key].score)
     .forEach((r, i) => scoreRanks.set(r.run_id, i + 1));
   rows.filter(r => r.scores?.[key]?.wall_s != null).sort((a,b) => a.scores[key].wall_s - b.scores[key].wall_s)
     .forEach((r, i) => wallRanks.set(r.run_id, i + 1));

   const effOf = r => {
     const sc = r.scores?.[key]?.score;
     if (sc == null || r.memory_gib == null || r.memory_gib <= 0 || key === 'aa_omniscience') return null;
     return Number(((sc / r.memory_gib) * 10).toFixed(2));
   };
   const winsOf = r => METRICS.filter(m => best[m] !== undefined && valOf(r, m) === best[m]).length;
   const covOf = r => METRICS.filter(m => valOf(r, m) !== null).length;

   if (thead) {
     thead.innerHTML = `<tr>
       <th data-sort="model_name">Model + Quant</th>
       <th data-sort="accelerator_class">Accel &amp; Mode</th>
       <th class="num" data-sort="memory_gib">Model Mem</th>
       <th class="num" data-sort="context_len">Context</th>
       <th class="num" data-sort="_cov">Suites</th>
       <th class="num" data-sort="${esc(key)}">${esc(meta.name)} ↑</th>
       <th class="num" data-sort="_wall">Wall Time ↓</th>
       <th class="num" data-sort="_eff">Score / 10 GiB ↑</th>
       <th class="num" data-sort="_wins">Top-1 Suites ↑</th>
     </tr>`;
     bindSortHeaders();
   }

   const effSortVal = (r, k) => {
     if (k === '_cov') return covOf(r);
     if (k === '_wall') return r.scores?.[key]?.wall_s ?? null;
     if (k === '_eff') return effOf(r);
     if (k === '_wins') return winsOf(r);
     return valOf(r, k);
   };
   const sorted = [...rows].sort((a, b) => {
     const va = effSortVal(a, sortKey), vb = effSortVal(b, sortKey);
     if (va === null && vb === null) return 0;
     if (va === null) return 1;
     if (vb === null) return -1;
     if (typeof va === 'string') return sortAsc ? va.localeCompare(vb) : vb.localeCompare(va);
     return sortAsc ? va - vb : vb - va;
   });

   tbody.innerHTML = sorted.map(r => {
     const sObj = r.scores?.[key];
     const sRank = scoreRanks.get(r.run_id);
     const wRank = wallRanks.get(r.run_id);
     const eff = effOf(r);
     const wins = winsOf(r);
     const suf = meta.unit === '%' ? '%' : (meta.unit === 'tok/s' ? ' t/s' : '');
     return `<tr data-run="${esc(r.run_id)}" onclick="selectRun('${esc(r.run_id)}')">
       <td><strong><span class="dot ${r.accelerator_class}" style="background:${colorOf(r)}"></span>${esc(r.model_name)}</strong><span class="subval">${esc(r.quantization)}</span></td>
       <td><span class="badge ${r.accelerator_class}">${r.accelerator_class.toUpperCase()}</span><span class="subval">${esc(r.concurrency_mode)}</span></td>
       <td class="num">${esc(fmtMem(r.memory_gib))}</td>
       <td class="num">${esc(fmtCtx(r.context_len))}</td>
       <td class="num">${covOf(r)} / 6</td>
       <td class="num ${sRank === 1 && rows.length > 1 ? 'best' : ''}">${sObj?.score != null ? `${sObj.score}${suf}<span class="rank-tag${sRank === 1 ? ' r1' : ''}">#${sRank}</span>` : '—'}</td>
       <td class="num">${sObj?.wall_s != null ? `${fmtMin(sObj.wall_s)}<span class="rank-tag${wRank === 1 ? ' r1' : ''}">#${wRank}</span>` : '—'}</td>
       <td class="num">${eff != null ? `${eff}` : '—'}</td>
       <td class="num ${wins > 0 ? 'best' : ''}">${wins}</td>
     </tr>`;
   }).join('');
   return;
 }

 if (thead) {
   thead.innerHTML = `<tr>
     <th data-sort="model_name">Model + Quant</th>
     <th data-sort="engine">Engine</th>
     <th data-sort="accelerator_class">Accel</th>
     <th data-sort="concurrency_mode">Mode</th>
     <th class="num" data-sort="memory_gib">Model Mem</th>
     <th class="num" data-sort="tooleval">ToolEval ↑</th>
     <th class="num" data-sort="humaneval_plus">HumanEval+ ↑</th>
     <th class="num" data-sort="hermes20">Hermes20 ↑</th>
     <th class="num" data-sort="aa_omniscience">AA-Omni ↑</th>
     <th class="num" data-sort="aa_lcr">AA-LCR ↑</th>
     <th class="num" data-sort="tb21_s01">TB2.1 S1 ↑</th>
     <th class="num" data-sort="agentperf">AgentPerf ↑</th>
   </tr>`;
   bindSortHeaders();
 }

 const sorted = [...rows].sort((a, b) => {
   const va = valOf(a, sortKey), vb = valOf(b, sortKey);
   if (va === null && vb === null) return 0;
   if (va === null) return 1;
   if (vb === null) return -1;
   if (typeof va === 'string') return sortAsc ? va.localeCompare(vb) : vb.localeCompare(va);
   return sortAsc ? va - vb : vb - va;
 });

 if (curTableMode === 'delta') {
   const base = rows.find(r => r.run_id === baselineRunId) || rows[0];
   if (hint) hint.textContent = `Head-to-Head Delta vs ${labelOf(base)} · green = higher score / less memory / faster wall time`;
   const deltaCell = (r, m, suf='') => {
     const obj = r.scores?.[m];
     if (!obj || obj.score == null) return '<td class="num">—</td>';
     const bObj = base.scores?.[m];
     const isBase = r.run_id === base.run_id;
     if (isBase || !bObj || bObj.score == null) {
       return `<td class="num">${obj.score}${suf}<span class="subval">${isBase ? 'baseline' : 'no base'}</span></td>`;
     }
     const dHtml = fmtDelta(obj.score - bObj.score, suf, false);
     let speedNote = '';
     if (obj.wall_s && bObj.wall_s) {
       const ratio = bObj.wall_s / obj.wall_s;
       speedNote = ratio >= 1 ? ` · ${ratio.toFixed(1)}× faster` : ` · ${(1/ratio).toFixed(1)}× slower`;
     }
     return `<td class="num">${dHtml}<span class="subval">${obj.score}${suf}${esc(speedNote)}</span></td>`;
   };
   tbody.innerHTML = sorted.map(r => {
     const isBase = r.run_id === base.run_id;
     const memHtml = r.memory_gib == null ? '—' : (isBase || base.memory_gib == null
       ? `${esc(fmtMem(r.memory_gib))}${isBase ? '<span class="subval">baseline</span>' : ''}`
       : `${fmtDelta(r.memory_gib - base.memory_gib, ' GiB', true)}<span class="subval">${esc(fmtMem(r.memory_gib))}</span>`);
     return `<tr class="${isBase ? 'baseline-row' : ''}" data-run="${esc(r.run_id)}" onclick="selectRun('${esc(r.run_id)}')">
       <td><strong><span class="dot ${r.accelerator_class}" style="background:${colorOf(r)}"></span>${esc(r.model_name)}</strong>${isBase ? '<span class="base-tag">BASE</span>' : ''}<span class="subval">${esc(r.quantization)}</span></td>
       <td>${esc(r.engine)}<span class="subval">${esc(r.date)} · ${esc(r.status)}</span></td>
       <td><span class="badge ${r.accelerator_class}">${r.accelerator_class.toUpperCase()}</span></td>
       <td>${esc(r.concurrency_mode)}</td>
       <td class="num">${memHtml}</td>
       ${deltaCell(r,'tooleval')}
       ${deltaCell(r,'humaneval_plus','%')}
       ${deltaCell(r,'hermes20')}
       ${deltaCell(r,'aa_omniscience')}
       ${deltaCell(r,'aa_lcr','%')}
       ${deltaCell(r,'tb21_s01','%')}
       ${deltaCell(r,'agentperf',' t/s')}
     </tr>`;
   }).join('');
   return;
 }

 if (hint) hint.textContent = 'Click any column header to sort · gold = highest displayed score, not matched-condition winner · click a row to inspect';
 const cell = (r, m, suf='') => {
   const obj = r.scores?.[m];
   if (!obj || obj.score == null) return '<td class="num">—</td>';
   const isBest = best[m] !== undefined && obj.score === best[m] && rows.length > 1;
   const sub = obj.raw ? obj.raw : (obj.wall_s ? `${(obj.wall_s/60).toFixed(1)}m` : '');
   const wall = (obj.raw && obj.wall_s) ? ` · ${(obj.wall_s/60).toFixed(1)}m` : '';
   const pct = m === 'aa_omniscience' ? Math.max(0, Math.min(100, (obj.score + 100) / 2)) : (m === 'agentperf' ? (best.agentperf ? Math.max(0, Math.min(100, obj.score / best.agentperf * 100)) : 100) : Math.max(0, Math.min(100, obj.score)));
   return `<td class="num heat-cell ${isBest ? 'best' : ''}">${obj.score}${suf}${sub ? `<span class="subval">${esc(sub)}${esc(wall)}</span>` : ''}<span class="heat-bar"><span class="heat-fill" style="width:${pct.toFixed(1)}%;background:${colorOf(r)}"></span></span></td>`;
 };

 tbody.innerHTML = sorted.map(r => `
   <tr data-run="${esc(r.run_id)}" onclick="selectRun('${esc(r.run_id)}')">
     <td><strong><span class="dot ${r.accelerator_class}" style="background:${colorOf(r)}"></span>${esc(r.model_name)}</strong><span class="subval">${esc(r.quantization)}${r.memory_gib != null ? ' · ' + esc(fmtMem(r.memory_gib)) : ''}</span></td>
     <td>${esc(r.engine)}<span class="subval">${esc(r.date)} · ${esc(r.status)}</span></td>
     <td><span class="badge ${r.accelerator_class}">${r.accelerator_class.toUpperCase()}</span></td>
     <td>${esc(r.concurrency_mode)}</td>
     <td class="num">${esc(fmtMem(r.memory_gib))}</td>
     ${cell(r,'tooleval')}
     ${cell(r,'humaneval_plus','%')}
     ${cell(r,'hermes20')}
     ${cell(r,'aa_omniscience')}
     ${cell(r,'aa_lcr','%')}
     ${cell(r,'tb21_s01','%')}
     ${cell(r,'agentperf',' t/s')}
   </tr>
 `).join('');
}
"""
