"""Every atlas row must identify its own bar, not an entry in a separate key."""
import unittest
import xml.etree.ElementTree as ET

from visuals import overview_svg


class RankedAtlasTests(unittest.TestCase):
    def test_direct_labels_follow_each_suites_signed_scores(self):
        fixtures = [('Alpha & Co (GPU)', -39, 92), ('Beta (NPU)', -2, None),
                    ('Gamma <HTR>', 0, 17), ('Delta GPU', -2, 98)]
        runs = [dict(run_id=str(i), model_name=name, concurrency_mode='Solo',
                     scores={'aa_omniscience': {'score': omni}, 'tooleval': {'score': tool}})
                for i, (name, omni, tool) in enumerate(fixtures)]
        root = ET.fromstring(overview_svg(runs))
        ns = {'s': 'http://www.w3.org/2000/svg'}
        for suite, col in [('aa_omniscience', 1), ('tooleval', 2)]:
            rows = root.findall(f'.//s:g[@data-metric="{suite}"]/s:g[@class="chart-row"]', ns)
            actual = []
            for row in rows:
                name = row.find('s:text[@class="model-name"]', ns)
                score = row.find('s:text[@class="score"]', ns)
                if name is None or score is None or score.text is None:
                    self.fail('Each bar must have visible name and score text')
                self.assertIsNotNone(row.find('s:rect', ns))
                actual.append((' '.join(''.join(name.itertext()).split()), float(score.text)))
            eligible = [(f[0], f[col]) for f in fixtures if f[col] is not None]
            self.assertEqual(actual, sorted(eligible, key=lambda pair: -pair[1]))
