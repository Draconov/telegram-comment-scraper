"""Offline integrity checks for the published aggregate snapshot."""
import csv
import hashlib
import json
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'research' / 'evaluation' / 'classification'


def rows(name):
    with (DATA / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


class ClassificationSummaryTest(unittest.TestCase):
    def test_configurations_and_confusion_counts(self):
        metrics = rows('classification_metrics.csv')
        expected = {(r, l, c) for r in ('ngrams', 'tfidf', 'mBERT', 'UkrBERT')
                    for l in ('OFF', 'TYPE', 'TARGET') for c in ('RF', 'XGB')}
        key = lambda x: (x['representation'], x['label'], x['classifier'])
        self.assertEqual(len(metrics), 24)
        self.assertEqual({key(x) for x in metrics}, expected)
        cells = defaultdict(list)
        for cell in rows('confusion_matrices.csv'):
            cells[key(cell)].append(cell)
        self.assertEqual(set(cells), expected)
        for row in metrics:
            group = cells[key(row)]
            total = sum(int(x['count']) for x in group)
            correct = sum(int(x['count']) for x in group if x['true'] == x['predicted'])
            self.assertEqual(total, int(row['test_n']))
            self.assertAlmostEqual(correct / total, float(row['accuracy']))
            labels = sorted({x['true'] for x in group})
            ps, rs, fs = [], [], []
            for label in labels:
                tp = sum(int(x['count']) for x in group if x['true'] == x['predicted'] == label)
                predicted = sum(int(x['count']) for x in group if x['predicted'] == label)
                actual = sum(int(x['count']) for x in group if x['true'] == label)
                p = tp / predicted if predicted else 0
                r = tp / actual if actual else 0
                ps.append(p); rs.append(r); fs.append(2*p*r/(p+r) if p+r else 0)
            for values, field in [(ps, 'precision_macro'), (rs, 'recall_macro'), (fs, 'f1_macro')]:
                self.assertAlmostEqual(sum(values)/len(values), float(row[field]))

    def test_snapshot_dimensions_and_provenance(self):
        summary = json.loads((DATA / 'run_summary.json').read_text())
        self.assertEqual(summary['eligible_rows'], 980)
        self.assertEqual(summary['original_rows'], sum(summary['exclusions'].values()))
        self.assertEqual(summary['seed'], 42)
        dimensions = rows('representation_sizes.csv')
        self.assertEqual({x['representation']: int(x['dimensions']) for x in dimensions},
                         {'ngrams': 37687, 'tfidf': 8223, 'mBERT': 768, 'UkrBERT': 768})
        self.assertTrue(all(int(x['rows']) == 980 for x in dimensions))
        sim = rows('cosine_similarity.csv')
        self.assertEqual(len(sim), 16)
        self.assertTrue(all(-1 <= float(x['mean_cosine']) <= 1 for x in sim))
        self.assertEqual(len(rows('label_statistics.csv')), 8)
        self.assertNotIn('Source', {x['dimension'] for x in rows('label_statistics.csv')})
        self.assertEqual(summary['script_sha256'], hashlib.sha256((ROOT / 'analysis/classification/run_experiments.py').read_bytes()).hexdigest())


if __name__ == '__main__':
    unittest.main()
