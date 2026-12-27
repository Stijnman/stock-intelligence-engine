"""Synthetic config mappings only; no analysis, actual data or providers."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from sie import config


DEFAULTS = {"general": {"enabled": False, "label": "fixture"}, "tickers": {"sample": {}}}


class ConfigShapeTests(unittest.TestCase):
    def load(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'config.yaml'
            if text is not None:
                path.write_text(text, encoding='utf-8')
            with patch.object(config, 'DEFAULT_CONFIG', DEFAULTS):
                return config.load_config(path)

    def test_falsey_non_mapping_root_rejected(self):
        for text in ('false', '0', '[]', '""'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.load(text)

    def test_known_mapping_sections_cannot_be_replaced_by_scalars(self):
        for text in ('general: false', 'general: 1', 'general: []', 'general: null'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.load(text)

    def test_invalid_section_names_rejected(self):
        for text in ('1: value', 'true: value', '"": value', '" ": value'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.load(text)

    def test_empty_missing_and_valid_mapping_preserve_contract(self):
        self.assertEqual(self.load(None), DEFAULTS)
        self.assertEqual(self.load(''), DEFAULTS)
        self.assertEqual(self.load('{}'), DEFAULTS)
        loaded = self.load('general:\n  enabled: true\ncustom:\n  label: sample\ntickers: {}\n')
        self.assertEqual(loaded, {'general': {'enabled': True, 'label': 'fixture'}, 'custom': {'label': 'sample'}, 'tickers': {}})
        loaded['general']['label'] = 'changed'
        self.assertEqual(DEFAULTS['general']['label'], 'fixture')


if __name__ == '__main__':
    unittest.main()
