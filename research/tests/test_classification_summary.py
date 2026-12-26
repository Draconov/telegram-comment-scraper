"""Offline integrity checks for whichever aggregate snapshot is published."""
import csv
import json
import math
import unittest
from collections import defaultdict
from pathlib import Path

from research.scripts.publish_classification_run import (CONFIGS, LABELS, REPS, COMPARISONS, scores, table, class_svg, key)

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'research' / 'evaluation' / 'classification'


def rows(name):
    with (DATA / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


class ClassificationSummaryTest(unittest.TestCase):
    def test_configurations_and_confusion_counts(self):
        metrics = rows('classification_metrics.csv')
        self.assertEqual(len(metrics), len(CONFIGS))
        self.assertEqual({key(x) for x in metrics}, CONFIGS)
        cells = defaultdict(dict)
        for cell in rows('confusion_matrices.csv'):
            k=key(cell); pair=cell['true'],cell['predicted']
            self.assertNotIn(pair,cells[k]); cells[k][pair]=int(cell['count'])
        self.assertEqual(set(cells),CONFIGS)
        for row in metrics:
            group=cells[key(row)]; labels=LABELS[row['label']]
            self.assertEqual(set(group),{(a,b) for a in labels for b in labels})
            self.assertTrue(all(v>=0 for v in group.values()))
            self.assertEqual(sum(group.values()),int(row['test_n']))
            for field,value in scores(group,labels).items(): self.assertAlmostEqual(value,float(row[field]))

    def test_snapshot_dimensions_and_provenance(self):
        summary=json.loads((DATA/'run_summary.json').read_text())
        n=summary['eligible_rows']; counts=summary['label_counts']
        self.assertGreater(n,0); self.assertEqual(summary['original_rows'],sum(summary['exclusions'].values()))
        self.assertEqual(summary['exclusions'][''],n); self.assertEqual(summary['seed'],42)
        self.assertTrue(all(sum(c.values())==n for c in counts.values()))
        self.assertEqual(counts['TYPE']['TIN']+counts['TYPE']['UNT'],counts['OFF']['O'])
        self.assertEqual(counts['TYPE'].get('NA',0),counts['OFF']['N'])
        self.assertEqual(sum(counts['TARGET'][c] for c in LABELS['TARGET']),counts['TYPE']['TIN'])
        dimensions=rows('representation_sizes.csv')
        self.assertEqual(len(dimensions),len(REPS)); self.assertEqual({x['representation'] for x in dimensions},set(REPS))
        self.assertTrue(all(int(x['rows'])==n and int(x['dimensions'])>0 for x in dimensions))
        sim=rows('cosine_similarity.csv'); self.assertEqual(len(sim),16)
        self.assertEqual({(x['representation'],x['comparison']) for x in sim},{(r,c) for r in REPS for c in COMPARISONS})
        self.assertTrue(all(-1<=float(x['mean_cosine'])<=1 for x in sim))
        self.assertEqual(len(rows('label_statistics.csv')),8)
        self.assertNotIn('Source',{x['dimension'] for x in rows('label_statistics.csv')})
        self.assertEqual(summary['prediction_rows'],sum(int(x['test_n']) for x in rows('classification_metrics.csv')))
        self.assertEqual(summary['figures_verified'],17)
        for row in rows('classification_metrics.csv'):
            eligible=sum(counts[row['label']][lab] for lab in LABELS[row['label']])
            self.assertEqual(int(row['train_n'])+int(row['test_n']),eligible)
            self.assertEqual(int(row['test_n']),math.ceil(.2*eligible))
        self.assertTrue(all(m['missing_keys_after_validation']==[] and m['mismatched_keys']==[] for m in summary['models']))
        self.assertRegex(summary['input_manifest_sha256'],r'^[0-9a-f]{64}$')

    def test_generated_readmes_and_class_chart(self):
        summary=json.loads((DATA/'run_summary.json').read_text())
        metrics={key(x):x for x in rows('classification_metrics.csv')}
        expected=table(metrics,True)
        for file in (ROOT/'README.md', ROOT/'research/RESEARCH_RESULTS_SUMMARY.md', DATA/'README.md'):
            text=file.read_text(encoding='utf-8'); self.assertIn(expected,text)
            self.assertIn(f"`{summary['source_run']}`",text)
        self.assertEqual((DATA/'figures/class_distribution.svg').read_bytes().replace(b'\r\n',b'\n'),class_svg(summary['label_counts']))


if __name__ == '__main__':
    unittest.main()
