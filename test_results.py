"""Checks on published data only. They never load weights or request a token."""
from pathlib import Path
import csv
import json
import hashlib
import unittest
from PIL import Image
from build_dashboard import DOCS, ROOT, render
from checks import POLICIES, decide, score
from cases import KINDS


def load(path):
    return json.loads((DOCS/path).read_text(encoding='utf8'))


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load('decisions.json')
        cls.meta = load('run.json')
        cls.groups = {g: [r for r in cls.rows if r['source'] == g] for g in ('stress', 'cord')}

    def test_source_fingerprints(self):
        for name, expected in self.meta['source_sha256'].items():
            source = (ROOT/name).read_bytes().replace(b'\r\n', b'\n')
            self.assertEqual(hashlib.sha256(source).hexdigest(), expected, name)

    def test_corpus(self):
        self.assertEqual(len({r['id'] for r in self.rows}), len(self.rows))
        self.assertEqual([len(g) for g in self.groups.values()], [64, 95])
        excluded = load('cord_excluded.json')
        self.assertEqual(len(excluded), 5)
        self.assertEqual({r['id'] for r in self.groups['cord'] + excluded},
                         {f'CORD-{i:03}' for i in range(100)})
        labels = {r['id']:r for r in map(json.loads,(ROOT/'synthetic/labels.jsonl').read_text().splitlines())}
        for r in self.groups['stress']:
            self.assertEqual(r['gold'], labels[r['id']]['gold'])
            with Image.open(ROOT/'synthetic'/(r['id']+'.png')) as image:
                self.assertEqual(hashlib.sha256(image.convert('RGB').tobytes()).hexdigest(), r['input_sha256'])

    def test_replay_and_totals(self):
        for row in self.rows:
            for policy in POLICIES:
                decision = decide(row['evidence'], policy)
                self.assertEqual(decision, row['decisions'][policy], row['id'])
                if decision['status'] != 'accept':
                    self.assertIsNone(decision['answer'])
        summary = load('summary.json')
        with (DOCS/'metrics.csv').open(newline='') as file:
            metrics = list(csv.DictReader(file))
        self.assertEqual(len(metrics), 6)
        for g,rows in self.groups.items():
            self.assertEqual(sum(r['retried'] for r in rows), self.meta['retry_counts'][g])
            for p in POLICIES:
                data = score(rows,p)
                self.assertEqual(summary[g][p],data)
                self.assertIn(dict(source=g,policy=p,**{k:str(v) for k,v in data.items()}),metrics)
        for kind in KINDS:
            rows = [r for r in self.groups['stress'] if r['kind']==kind]
            self.assertEqual(load('per_condition.json')[kind], {p:score(rows,p) for p in POLICIES})

    def test_tradeoff(self):
        verified = score(self.rows)
        self.assertEqual([verified[k] for k in ('accepted','wrong_accepted','review','abstain',
                          'unanswerable','false_release_on_unanswerable')],[93,0,61,5,16,0])
        self.assertEqual(score(self.rows,'direct')['wrong_accepted'],11)
        self.assertEqual(sum(r['gold'] is not None and r['evidence']['first']==r['gold']
                             and r['decisions']['verified']['status']!='accept' for r in self.rows),46)
        x = next(r for r in self.rows if r['id']=='IN-01-skewed')
        self.assertEqual([x['evidence'][k] for k in ['first','second','computed']],[66730,66730,70730])
        self.assertEqual(x['decisions']['verified']['status'],'review')

    def test_offline_demo(self):
        self.assertTrue(render()==(DOCS/'index.html').read_text(encoding='utf8'),
                        'Run python build_dashboard.py after changing the dashboard or evidence.')
