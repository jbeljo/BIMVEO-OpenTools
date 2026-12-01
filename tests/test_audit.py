import tempfile
import unittest
from pathlib import Path
from bim_audit import audit, main

class AuditTests(unittest.TestCase):
    def run_csv(self, content, required=('Category', 'Type'), delimiter=','):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'data.csv'
            p.write_text(content, encoding='utf-8')
            return audit(p, 'ElementId', required, delimiter)

    def test_clean(self):
        self.assertEqual(self.run_csv('ElementId,Category,Type\n1,Wall,A\n')['findings_count'], 0)

    def test_duplicate_and_missing(self):
        r = self.run_csv('ElementId,Category,Type\n1,Wall,\n1,Wall,A\n')
        self.assertEqual(r['findings_count'], 3)
        self.assertEqual(r['rows_with_findings'], 2)

    def test_missing_header(self):
        with self.assertRaises(ValueError):
            self.run_csv('ElementId,Category\n1,Wall\n')

    def test_semicolon(self):
        self.assertEqual(self.run_csv('ElementId;Category;Type\n1;Wall;A\n', delimiter=';')['findings_count'], 0)

    def test_bad_row(self):
        with self.assertRaises(ValueError):
            self.run_csv('ElementId,Category,Type\n1,Wall\n')

    def test_blank_id(self):
        self.assertEqual(self.run_csv('ElementId,Category,Type\n ,Wall,A\n')['findings_count'], 1)

    def test_duplicate_header(self):
        with self.assertRaises(ValueError):
            self.run_csv('ElementId,Category,Type,Type\n1,Wall,A,B\n')

    def test_output_protection(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'data.csv'
            p.write_text('ElementId,Category,Type\n1,Wall,A\n')
            with self.assertRaises(SystemExit) as ex:
                main([str(p), '--output', str(p)])
            self.assertEqual(ex.exception.code, 2)
            self.assertIn('1,Wall,A', p.read_text())
