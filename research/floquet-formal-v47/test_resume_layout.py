"""Tests for canonical resume layouts without access to private evidence."""
from pathlib import Path
import tempfile
import unittest

from checked_campaign import validate_layout


class LayoutTests(unittest.TestCase):
    def test_canonical(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / 'rows' / '0000').mkdir(parents=True)
            (out / 'rows' / '2399').mkdir()
            validate_layout(out)

    def test_unicode_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / 'rows' / '0000').mkdir(parents=True)
            (out / 'rows' / '\uff10\uff10\uff10\uff10').mkdir()
            with self.assertRaises(ValueError):
                validate_layout(out)

    def test_out_of_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / 'rows' / '2400').mkdir(parents=True)
            with self.assertRaises(ValueError):
                validate_layout(out)

    def test_non_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / 'rows').mkdir()
            (out / 'rows' / '0000').write_text('invalid', encoding='utf-8')
            with self.assertRaises(ValueError):
                validate_layout(out)


if __name__ == '__main__':
    unittest.main()
