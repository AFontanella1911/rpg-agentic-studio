import json
import subprocess
import sys

from test_distribution import QA_FILES, CHARACTER_FILES, PLAYTEST_FILES as FILES, ProjectFixture, ROOT, snapshot
from distribution.studio.playtest.run import copy_game

class Playtest(ProjectFixture):
    def setUp(self):
        super().setUp()
        self.route = self.game / 'route.json'
        self.route.write_text('[{"tile":[1,8,6]}]')
        (self.game / 'index.html').write_text('test')

    def attempt(self, expected, output=None, script=None):
        output = output or self.base / 'results'
        before = snapshot(self.game)
        proc = subprocess.run([sys.executable, script or ROOT / 'distribution' / FILES[1],
                               self.game, self.route, output, '--playwright', self.base / 'absent'],
                              text=True, capture_output=True)
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertEqual(snapshot(self.game), before)
        report = json.loads(proc.stdout)
        self.assertIn(expected, report['reason'])
        if output.is_dir() and (output / 'result.json').exists():
            self.assertEqual(json.loads((output / 'result.json').read_text()), report)

    def test_invalid_before_launch(self):
        for i, raw in enumerate([' ' * 65537, '[{"move":"up","move":"left"}]', '[', '[]', '{}', '[{"eval":"1"}]', '[{"confirm":false}]',
                                 '[{"tile":[true,0,1]}]', '[{"switch":[1,1]}]',
                                 '[{"move":"up","wait":0}]', '[{"wait":999999}]',
                                 json.dumps([{'confirm': True}] * 201)]):
            with self.subTest(raw=raw[:35]):
                self.route.write_text(raw)
                self.attempt('scenario', self.base / str(i))

    def test_copy_excludes_private_files(self):
        for name in ('save', 'saves', '.git', 'studio', 'node_modules'):
            directory = self.game / name
            directory.mkdir()
            (directory / 'private').write_text('private')
        (self.game / 'alias').symlink_to(self.game / 'save')
        copy = self.base / 'copy'
        copy_game(self.game, copy)
        self.assertTrue((copy / 'data/System.json').is_file())
        self.assertFalse((copy / 'alias').is_symlink())
        self.assertFalse(list(copy.rglob('private')))

    def test_output(self):
        link = self.base / 'link'
        link.symlink_to(self.game)
        for out in (self.game / 'out', link / 'out', self.base):
            self.attempt('output', out)

    def test_missing(self):
        self.attempt('playwright')
        self.assertTrue((self.base / 'results/result.json').is_file())

    def test_upgrade(self):
        self.history()
        self.git('checkout', '-qf', self.rev)
        self.git('rm', '-r', *['distribution/' + f for f in (*QA_FILES, *CHARACTER_FILES, *FILES)])
        self.git('commit', '-qm', '012')
        old = self.git('rev-parse', 'HEAD')
        self.git('checkout', self.rev, '--', 'distribution')
        self.git('commit', '-qm', '011.1')
        new = self.git('rev-parse', 'HEAD')
        self.cli('install', rev=old)
        self.cli('preview-update', rev=new)
        self.cli('update', rev=new)
        self.cli('check')
        self.assertEqual(self.route.read_text(), '[{"tile":[1,8,6]}]')
        for f in FILES:
            self.assertEqual((self.game / f).read_bytes(), self.sources[f])
        self.attempt('playwright', script=self.game / FILES[1])
        (self.game / FILES[1]).write_text('local edit')
        self.cli('check', FILES[1])
