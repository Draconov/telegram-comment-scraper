"""Check that publishing a generic profile never overwrites the thesis snapshot."""
import csv
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from research.scripts import publish_classification_run as publisher

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / publisher.PUBLIC


class LanguagePublicationTest(unittest.TestCase):
    def test_generic_output_is_namespaced(self):
        # Routing fixture only: reuse public aggregate values, not new language scores.
        summary = json.loads((DATA / 'run_summary.json').read_text())
        summary.update(input_format='labeled-csv', language='en')
        with (DATA / 'classification_metrics.csv').open(newline='') as stream:
            metrics = list(csv.DictReader(stream))
        with (DATA / 'representation_sizes.csv').open(newline='') as stream:
            sizes = list(csv.DictReader(stream))
        for row in metrics + sizes:
            if row['representation'] == 'UkrBERT':
                row['representation'] = 'LanguageBERT'
        splits = {('ngrams', label): {'one': 'test'} for label in publisher.LABELS}
        payload = {publisher.PUBLIC / 'classification_metrics.csv': b'fixture'}
        with patch.object(publisher, 'validate_run', return_value=(summary, payload, {publisher.key(row): row for row in metrics}, {row['representation']: row for row in sizes}, splits)):
            output, _ = publisher.generate(Path('unused'), 'routing-test')
        self.assertTrue(output)
        self.assertTrue(all(str(path).replace('\\', '/').startswith('research/case_studies/en/routing-test/') for path in output))
        self.assertNotIn(Path('README.md'), output)
        self.assertNotIn(publisher.PUBLIC / 'classification_metrics.csv', output)

    def test_generic_profile_rejects_blank_tokenizer(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            profile = json.loads((ROOT / 'analysis/classification/profiles/english.example.json').read_text())
            (folder / 'run_manifest.json').write_text(json.dumps({'seed': 42, 'input_format': 'labeled-csv', 'language': 'en', 'language_profile': profile, 'tokenizer': 'spaCy blank en'}))
            with self.assertRaisesRegex(ValueError, 'trained profile spaCy model required'):
                publisher.validate_run(folder)


if __name__ == '__main__':
    unittest.main()
