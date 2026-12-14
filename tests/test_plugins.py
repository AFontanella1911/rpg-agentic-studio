import hashlib
import runpy
import tempfile
import unittest
from pathlib import Path

from test_distribution import ProjectFixture, ROOT, snapshot

SKILL = '.agents/skills/discover-resources/'
SCRIPT = SKILL + 'scripts/plugin_checks.py'


class PluginPackage(ProjectFixture):
    def test_ac1(self):
        self.history()
        self.cli('install')
        for section in ('native', 'Engineer', 'QA', 'recovery', 'plugin_checks.py'):
            self.assertIn(section, (self.game / SKILL / 'SKILL.md').read_text())
        self.assertIn('check_order', runpy.run_path(str(self.game / SCRIPT)))


class PluginChecks(unittest.TestCase):
    def setUp(self):
        self.checks = runpy.run_path(str(ROOT / 'distribution' / SCRIPT))

    def test_ac2(self):
        check = self.checks['check_order']
        base = dict(name='Base', status=True)
        addon = dict(name='Feature', status=True)
        for entries, error in [([addon], 'missing'), ([dict(base, status=False), addon], 'disabled'),
                               ([addon, base], 'late'), ([base, base, addon], 'duplicate')]:
            with self.assertRaisesRegex(ValueError, error):
                check(entries, 'Feature', ['Base'])
        check([base, addon], 'Feature', ['Base'])
        check([addon], 'Feature', [])

    def test_ac5(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = [root / 'js/plugins.js', root / 'data/Map001.json']
            expected = {}
            for p in paths:
                p.parent.mkdir()
                p.write_bytes(b'edited')
                expected[p] = hashlib.sha256(p.read_bytes()).hexdigest()

            def recover():
                self.checks['check_hashes'](expected)
                for path in paths:
                    path.write_bytes(b'original')

            for p in paths:
                p.write_bytes(b'local')
                before = snapshot(root)
                with self.assertRaisesRegex(ValueError, p.name):
                    recover()
                self.assertEqual(snapshot(root), before)
                p.write_bytes(b'edited')
            recover()
            self.assertTrue(all(p.read_bytes() == b'original' for p in paths))
