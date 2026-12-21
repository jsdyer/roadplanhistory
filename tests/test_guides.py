from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from project_guides import GUIDES, LATEST, generate, project_rows, timeline
from navigation import finish_navigation

DATA = json.loads((ROOT / 'web/plans.json').read_text())


class GuideTests(unittest.TestCase):
    def test_standalone_history_pages_and_entry_links(self):
        home = (ROOT / 'web/index.html').read_text()
        with tempfile.TemporaryDirectory() as temporary:
            site = Path(temporary)
            home = generate(site, home, DATA)
            finish_navigation(site)
            self.assertEqual(len(list(site.rglob('index.html'))), 4)
            for key, guide in GUIDES.items():
                path = f'projects/{guide.slug}/'
                page = (site / path / 'index.html').read_text()
                self.assertIn(f'href="./{path}"', home)
                self.assertIn(f'href="../../#project={key}"', page)
                self.assertIn(f'rel="canonical" href="https://coolcode.ca/roadplanhistory/{path}"', page)
                self.assertIn(f'<h1>{guide.title}</h1>', page)
                self.assertIn(f'content="{guide.answer}"', page)
                self.assertEqual(page.count('/assets/tool-finder.js'), 1)
                self.assertNotIn('2022-2023.pdf', page)
                self.assertNotIn('$latest', page)
                self.assertIn(LATEST, page)
                for k, other in GUIDES.items():
                    self.assertEqual(f'href="../{other.slug}/"' in page, k != key)

    def test_argyle_years_stay_with_the_correct_edition(self):
        rows = project_rows(DATA, 'argyle')
        self.assertEqual([y for e, y, _, _, s in rows if e == 2027 and not s], [2028, 2029, 2030, 2031])
        self.assertIn((2026, 2025, 33, 6, 'Moved Out'), rows)
        self.assertIn((2027, 2031, 31, 2, ''), rows)
        self.assertIn((2026, 2028, 24, 3, ''), rows)

    def test_repeated_tancook_entries_keep_both_statuses(self):
        latest = [r for r in project_rows(DATA, 'tancook') if r[0] == 2027]
        self.assertEqual(latest, [(2027, 2026, 35, 2, 'Completed'), (2027, 2026, 35, 8, 'Section Completed')])
        self.assertEqual(timeline(DATA, 'tancook').count(LATEST+'#page=35'), 2)

    def test_burnside_keeps_lake_loon_separate(self):
        rows = project_rows(DATA, 'sackville')
        self.assertEqual(rows[0], (2025, 2024, 36, 1, 'Completed'))
        self.assertNotIn(LATEST, timeline(DATA, 'sackville'))

    def test_guard_against_stale_editorial_claims(self):
        data = deepcopy(DATA)
        data['rows'].remove(['argyle', 2026, 2025, 33, 6, 'Moved Out'])
        with self.assertRaises(ValueError):
            project_rows(data, 'argyle')
        data = deepcopy(DATA)
        data['sources'].append({'edition': 2027, 'url': LATEST})
        with self.assertRaises(ValueError):
            project_rows(data, 'falmouth')
