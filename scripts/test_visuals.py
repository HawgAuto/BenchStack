"""CPU-only regression checks: python3 -m unittest discover -s scripts -p 'test_*.py'."""
import copy
import json
import re
import subprocess
import unittest
import xml.etree.ElementTree as ET

import build_leaderboards as build
from visuals import overview_svg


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
        self.assertIn('4/7', text)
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
  assert((html.match(/class="chart-row"/g)||[]).length===expectedScores.length,'score row count');
  for(const r of expectedScores) assert(html.includes('data-run="'+r.run_id+'" data-value="'+r.scores[metric].score+'"'),'score identity/value');
  const timed=expected.filter(r=>r.scores?.[metric]?.wall_s != null);
  assert((node('wallChart').innerHTML.match(/class="chart-row"/g)||[]).length===timed.length,'wall count');
  for(const r of timed) assert(node('wallChart').innerHTML.includes('data-value="'+Number((r.scores[metric].wall_s/60).toFixed(2))+'"'),'wall conversion');
  assert(!html.includes('NaN') && !html.includes('undefined'),'invalid score');
 }
}
curFilter='all'; chartSelect.value='aa_omniscience'; render();
assert(node('scoreChart').innerHTML.includes('-39.5'),'negative score lost');
node('searchBox').value='does-not-exist';render();
assert(node('scoreChart').innerHTML.includes('No recorded values'),'empty state');
assert(!node('#lbTable tbody').innerHTML.trim(),'empty ledger');
console.log('All metric/filter combinations, values, wall conversions and empty states passed.');
"""
        result = subprocess.run(['node', '-e', prelude + script + checks], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
