"""CPU-only regression checks: python3 -m unittest discover -s scripts -p 'test_*.py'."""
import copy
import json
import re
import subprocess
import unittest
import xml.etree.ElementTree as ET

import build_leaderboards as build
from visuals import nothink_he_svg, overview_svg


class VisualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = build.load_runs()
        cls.hw = json.loads((build.DATA / 'hardware.json').read_text())

    def test_payload_exactly_preserves_source(self):
        page = build.build_html(self.runs, self.hw)
        match = re.search(r'const DATA = (.*);', page)
        assert match is not None
        data = json.loads(match[1])
        self.assertEqual(data['runs'], self.runs)
        self.assertEqual(data['hardware'], self.hw)

    def test_deterministic_assets(self):
        for fn in [lambda: build.build_html(self.runs, self.hw),
                   lambda: build.build_readme(self.runs, self.hw),
                   lambda: overview_svg(self.runs)]:
            self.assertEqual(fn(), fn())

    def test_svg_values_labels_and_valid_xml(self):
        svg = overview_svg(self.runs)
        root = ET.fromstring(svg)
        text = ''.join(root.itertext())
        for r in self.runs:
            # Runs with no score in any of the six suites are named only in the absence footnote.
            plotted = any(obj.get('score') is not None
                          for k, obj in r.get('scores', {}).items() if k != 'agentperf')
            if plotted:
                self.assertIn(r['model_name'].partition(' (')[0], text)
            if plotted and r.get('memory_gib') is not None:
                self.assertIn(f"{r['memory_gib']:g} GiB", text)
            for key, obj in r.get('scores', {}).items():
                if key != 'agentperf' and obj.get('score') is not None:
                    self.assertIn(f'{obj["score"]:g}', text)
        self.assertIn('8/8', text)
        self.assertIn('Missing scores', text)

    def test_chart_labels_carry_active_memory_inside_the_config_parens(self):
        from visuals import display_label
        self.assertEqual(display_label({'model_name': 'M (HTR v3)', 'memory_gib': 96}),
                         'M (HTR v3 · 96 GiB)')
        self.assertEqual(display_label({'model_name': 'M (NPU SO4)', 'memory_gib': 30.0}),
                         'M (NPU SO4 · 30 GiB)')
        self.assertEqual(display_label({'model_name': 'M (HTR v3)'}), 'M (HTR v3)')
        self.assertEqual(display_label({'model_name': 'NoParens', 'memory_gib': 2}),
                         'NoParens (2 GiB)')
        # The shipped JS must agree with the Python label rule.
        match = re.search(r'<script>(.*?)</script>', build.build_html(self.runs, self.hw), re.S)
        assert match is not None
        check = """
const runs = DATA.runs.filter(r => r.memory_gib != null);
assert(runs.length > 0, 'no run carries memory');
for (const r of runs) {
  const label = labelOf(r);
  assert(label.includes(`${Number(r.memory_gib)} GiB`), 'memory missing from ' + r.run_id);
  if (r.model_name.endsWith(')')) {
    assert(label.startsWith(r.model_name.slice(0, r.model_name.lastIndexOf(')'))), 'name mangled ' + r.run_id);
    assert(label.endsWith(')') && label.includes('\u00b7'), 'tag not inside parens ' + r.run_id);
  }
}
assert(labelOf({model_name: 'Plain', memory_gib: null}) === 'Plain', 'plain name changed');
console.log('memory labels ok');
"""
        prelude = "const nodes=new Map();function node(k){if(!nodes.has(k))nodes.set(k,{innerHTML:'',textContent:'',value:'',onclick:null});return nodes.get(k);}\n" \
                  "const document={getElementById:node,querySelector:node,querySelectorAll:()=>[]};\n" \
                  "function assert(ok,msg){if(!ok)throw Error(msg);}\n"
        result = subprocess.run(['node', '-e', prelude + match[1] + check], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_script_payload_cannot_close_script(self):
        runs = copy.deepcopy(self.runs)
        runs[0]['notes'] = '</script><img src=x onerror=alert(1)>'
        page = build.build_html(runs, self.hw)
        self.assertEqual(page.count('</script>'), 1)
        match = re.search(r'const DATA = (.*);', page)
        assert match is not None
        self.assertEqual(json.loads(match[1])['runs'], runs)

    def test_javascript_all_metrics_and_filters(self):
        match = re.search(r'<script>(.*?)</script>', build.build_html(self.runs, self.hw), re.S)
        assert match is not None
        script = match[1]
        # Minimal DOM adapter tests the shipped JS itself, not a duplicate reducer.
        prelude = """
const nodes = new Map();
function node(k) { if (!nodes.has(k)) nodes.set(k,{innerHTML:'',textContent:'',value:'',onclick:null}); return nodes.get(k); }
const document = { getElementById:node, querySelector:node, querySelectorAll:()=>[] };
function assert(ok,msg) { if(!ok) throw Error(msg); }
"""
        checks = """
for (const filter of ['all','Qwen4-35B-A3B','npu','gpu','b1']) {
 curFilter=filter;
 for (const metric of METRICS) {
  chartSelect.value=metric; render();
  const expected=DATA.runs.filter(r => filter==='all' || (filter==='b1' ? r.concurrency_mode.includes('B=1 Solo') : filter==='Qwen4-35B-A3B' ? r.model_family===filter : r.accelerator_class===filter));
  const expectedScores=expected.filter(r=>r.scores?.[metric]?.score != null);
  const html=node('scoreChart').innerHTML;
  assert((html.match(/class="chart-row/g)||[]).length===expectedScores.length,'score row count');
  for(const r of expectedScores) assert(html.includes('data-run="'+r.run_id+'" data-value="'+r.scores[metric].score+'"'),'score identity/value');
  const timed=expected.filter(r=>r.scores?.[metric]?.wall_s != null);
  assert((node('wallChart').innerHTML.match(/class="chart-row/g)||[]).length===timed.length,'wall count');
  for(const r of timed) assert(node('wallChart').innerHTML.includes('data-value="'+Number((r.scores[metric].wall_s/60).toFixed(2))+'"'),'wall conversion');
  assert(!html.includes('NaN') && !html.includes('undefined'),'invalid score');
 }
}
curFilter='all'; chartSelect.value='aa_omniscience'; render();
assert(node('scoreChart').innerHTML.includes('-4.5'),'negative score lost');
node('searchBox').value='does-not-exist';render();
assert(node('scoreChart').innerHTML.includes('No recorded values'),'empty state');
assert(!node('#lbTable tbody').innerHTML.trim(),'empty ledger');
console.log('All metric/filter combinations, values, wall conversions and empty states passed.');
"""
        result = subprocess.run(['node', '-e', prelude + script + checks], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_nothink_he_svg_valid_xml(self):
        svg = nothink_he_svg(self.runs)
        self.assertTrue(svg)
        root = ET.fromstring(svg)
        text = ''.join(root.itertext())
        self.assertIn('Thinking-OFF Parity', text)
        for r in self.runs:
            nt = (r.get('ablations') or {}).get('humaneval_plus_nothink')
            if nt and nt.get('score') is not None:
                self.assertIn(f"{nt['score']:.2f}%", text)

    def test_tradeoff_explorer_pareto_and_table_modes(self):
        match = re.search(r'<script>(.*?)</script>', build.build_html(self.runs, self.hw), re.S)
        assert match is not None
        script = match[1]
        prelude = """
const nodes = new Map();
function node(k) { if (!nodes.has(k)) nodes.set(k,{innerHTML:'',textContent:'',value:'',onclick:null}); return nodes.get(k); }
const document = { getElementById:node, querySelector:node, querySelectorAll:()=>[] };
function assert(ok,msg) { if(!ok) throw Error(msg); }
"""
        checks = """
// 1. Test all 3 tradeoff plot modes x linear/logX x suites
for (const plot of ['size_quality', 'speed_quality', 'speed_size']) {
  for (const useLog of [false, true]) {
    curPlot = plot; logX = useLog; showPareto = true; curFilter = 'all';
    for (const metric of ['tooleval', 'humaneval_plus', 'hermes20', 'aa_omniscience', 'aa_lcr', 'tb21_s01']) {
      chartSelect.value = metric; render();
      const svg = node('tradeoffPlot').innerHTML;
      assert(svg.includes('<svg'), 'missing svg for ' + plot + '/' + metric);
      assert(!svg.includes('NaN') && !svg.includes('Infinity') && !svg.includes('undefined'), 'bad coords in ' + plot + '/' + metric);
    }
  }
}

// 2. Verify exact Pareto frontier on Size vs Quality for AA-LCR:
//    HTR-SO4 (14.9G, 81%), Atlas NVFP4 (37.5G, 83%), CiruHaloUltra (58G, 84%), and ERNIE-5.5 (107G, 85%) are Pareto-optimal;
//    Halogen HT4 (18G, 73%) and Ciru MASTERCLASS (39.7G, 75%) are dominated.
curPlot = 'size_quality'; logX = false; showPareto = true; curFilter = 'all'; chartSelect.value = 'aa_lcr'; render();
const lcrSvg = node('tradeoffPlot').innerHTML;
assert(lcrSvg.includes('data-run="qwen4-35b-npu-htr-so4-1207mtp-b1-clean" data-x="14.9" data-y="81" data-pareto="1"'), 'SO4 should be Pareto on AA-LCR');
assert(lcrSvg.includes('data-run="qwen4-35b-gpu-radixark-nvfp4-atlas-b1-clean" data-x="37.5" data-y="83" data-pareto="1"'), 'Atlas should be Pareto on AA-LCR');
assert(lcrSvg.includes('data-run="qwen4-35b-gpu-ciruhaloultra-b1-clean" data-x="58" data-y="84" data-pareto="1"'), 'CiruHaloUltra should be Pareto on AA-LCR');
assert(lcrSvg.includes('data-run="ernie55-flash-htr-v3" data-x="107" data-y="85" data-pareto="1"'), 'ERNIE should be Pareto on AA-LCR');
assert(lcrSvg.includes('data-run="qwen4-35b-gpu-halogen-0223-b1-clean" data-x="18" data-y="73" data-pareto="0"'), 'Halogen should be dominated on AA-LCR');
assert(lcrSvg.includes('data-run="qwen4-35b-gpu-ciru-masterclass-v52-b1-clean" data-x="39.7" data-y="75" data-pareto="0"'), 'MASTERCLASS should be dominated on AA-LCR');
assert(lcrSvg.includes('class="pareto-line"'), 'Pareto frontier line missing');

// 2b. Verify ERNIE appears on ALL 3 tradeoff plots & both bar charts for AA-Omniscience & AA-LCR, and suite pills switch suites cleanly
for (const suite of ['aa_omniscience', 'aa_lcr']) {
  selectSuite(suite);
  assert(chartSelect.value === suite, 'selectSuite did not update chartSelect');
  assert(node('atlasSuitePills').innerHTML.includes(`data-suite-pill="${suite}"`), 'suite pill missing');
  for (const plot of ['size_quality', 'speed_quality', 'speed_size']) {
    curPlot = plot; render();
    assert(node('tradeoffPlot').innerHTML.includes('data-run="ernie55-flash-htr-v3"'), `ERNIE missing on ${plot}/${suite}`);
  }
  assert(node('scoreChart').innerHTML.includes('data-run="ernie55-flash-htr-v3"'), `ERNIE missing on scoreChart/${suite}`);
  assert(node('wallChart').innerHTML.includes('data-run="ernie55-flash-htr-v3"'), `ERNIE missing on wallChart/${suite}`);
}

// 3. Verify inspector updates on selectRun and includes ERNIE TB2.1 correction note
selectRun('ernie55-flash-htr-v3');
const insp = node('tradeoffInspector').innerHTML;
assert(insp.includes('ERNIE-5.5-Flash') && insp.includes('Audit Correction') && insp.includes('5/8'), 'ERNIE inspector missing correction');

// 4. Verify Head-to-Head Delta mode against HTR-SO4 baseline
curTableMode = 'delta'; baselineRunId = 'qwen4-35b-npu-htr-so4-1207mtp-b1-clean'; chartSelect.value = 'hermes20'; render();
const deltaBody = node('#lbTable tbody').innerHTML;
assert(deltaBody.includes('BASE'), 'baseline badge missing');
assert(deltaBody.includes('+92.1 GiB'), 'ERNIE memory delta vs SO4 missing');
assert(deltaBody.includes('+5.25'), 'ERNIE Hermes20 score delta vs SO4 missing');
assert(!deltaBody.includes('NaN') && !deltaBody.includes('undefined'), 'bad values in delta table');

// 4b. Verify Thinking-OFF HumanEval+ parity table populates cleanly
assert(node('#nothinkTable tbody').innerHTML.includes('89.63%'), 'Thinking-OFF table missing scores');

// 5. Verify Efficiency & Ranks mode (and signed AA-Omniscience omits Score/10 GiB)
curTableMode = 'efficiency'; chartSelect.value = 'hermes20'; render();
const effBody = node('#lbTable tbody').innerHTML;
assert(effBody.includes('#1') && !effBody.includes('NaN') && !effBody.includes('undefined'), 'bad values in efficiency table');
chartSelect.value = 'aa_omniscience'; render();
assert(!node('#lbTable tbody').innerHTML.includes('NaN'), 'NaN in signed-suite efficiency table');

console.log('Tradeoff explorer, Pareto math, inspector, delta and efficiency table modes passed.');
"""
        result = subprocess.run(['node', '-e', prelude + script + checks], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_nothink_he_svg_valid_xml(self):
        svg = nothink_he_svg(self.runs)
        self.assertTrue(svg)
        root = ET.fromstring(svg)
        text = ''.join(root.itertext())
        self.assertIn('Thinking-OFF Parity', text)
        for r in self.runs:
            nt = (r.get('ablations') or {}).get('humaneval_plus_nothink')
            if nt and nt.get('score') is not None:
                self.assertIn(f"{nt['score']:.2f}%", text)


if __name__ == '__main__':
    unittest.main()
