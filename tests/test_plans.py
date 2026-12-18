from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate import validate, check
from extract import project_key

DATA=json.loads((ROOT/'web/plans.json').read_text())


class PlanTests(unittest.TestCase):
    def test_reviewed_pages_and_status_labels(self):
        check(ROOT)
        self.assertEqual(len(DATA['projects']),31)
        self.assertEqual(Counter(r[-1] for r in DATA['rows']),
                         {'':188, 'Section Completed':26, 'Started':19, 'Completed':12,
                          'Carried Forward':9, 'Moved Out':2})
        self.assertIn(['argyle',2025,2025,7,6,''],DATA['rows'])
        self.assertIn(['argyle',2026,2028,24,3,''],DATA['rows'])
        self.assertIn(['aerotech',2026,2025,33,3,'Completed'],DATA['rows'])

    def test_invalid_and_duplicated_rows_are_rejected(self):
        for change in ({1:1999},{3:0},{2:2031},{5:'Completed'},{5:'Open'},{0:'fake-key'}):
            sample=deepcopy(DATA)
            for pos,value in change.items():
                sample['rows'][0][pos]=value
            with self.assertRaises(ValueError):
                validate(sample)
        sample=deepcopy(DATA)
        sample['rows'].append(sample['rows'][0])
        sample['listings']+=1
        with self.assertRaises(ValueError):
            validate(sample)

    def test_missing_rows_and_unsafe_sources_fail(self):
        sample=deepcopy(DATA)
        sample['rows'].pop()
        with self.assertRaises(ValueError):
            validate(sample)
        sample=deepcopy(DATA)
        sample['sources'][0]['url']='javascript:bad()'
        with self.assertRaises(ValueError):
            validate(sample)

    def test_ambiguous_project_names_are_never_merged(self):
        patterns={'one':'highway 103','two':'exit 6'}
        self.assertEqual(project_key('Highway 103',patterns),'one')
        for description in ('Highway 103 Exit 6','Fog road'):
            with self.assertRaises(ValueError):
                project_key(description,patterns)
