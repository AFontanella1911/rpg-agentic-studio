from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

MCP = Path(__file__).resolve().parents[1] / 'distribution/studio/mcp'


class GuardTests(unittest.TestCase):
    def test_conflict(self):
        guard = runpy.run_path(str(MCP / 'map_guard.py'))
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'Map001.json'
            backup = Path(tmp) / 'backup'
            target.write_bytes(b'original')
            backup.write_bytes(b'original')
            target.write_bytes(b'expected')
            expected = guard['digest'](target)
            target.write_bytes(b'local')
            for operation in ('check', 'restore'):
                with self.assertRaises(SystemExit):
                    guard['guard'](operation, target, backup, expected)
                self.assertEqual(target.read_bytes(), b'local')
            target.write_bytes(b'expected')
            guard['guard']('restore', target, backup, expected)
            self.assertEqual(target.read_bytes(), b'original')

    def test_wrong_root(self):
        result = subprocess.run([sys.executable, MCP / 'launch.py'], cwd=MCP,
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Wrong project', result.stderr)

    @unittest.skipUnless(sys.platform == 'darwin', 'macOS project protection')
    def test_qa_descendant(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            folder = root / 'studio/mcp'
            package = folder / 'node_modules/rpgmaker-mz-mcp'
            (package / 'dist').mkdir(parents=True)
            (package / 'package.json').write_text('{"version":"1.4.0"}')
            (root / 'game.rmmzproject').touch()
            (root / 'data').mkdir()
            (root / 'data/System.json').write_text('{}')
            shutil.copy(MCP / 'launch.py', folder)
            (package / 'dist/index.js').write_text("""
const child = require('node:child_process');
child.execFileSync(process.execPath, ['-e',
  "require('node:fs').writeFileSync('probe', 'changed')"], {stdio:'inherit'});
""")
            cmd = [sys.executable, folder / 'launch.py']
            qa = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
            self.assertNotEqual(qa.returncode, 0)
            self.assertIn('EPERM', qa.stderr)
            self.assertFalse((root / 'probe').exists())
            subprocess.run(cmd + ['--engineer'], cwd=root, check=True)
            self.assertEqual((root / 'probe').read_text(), 'changed')
