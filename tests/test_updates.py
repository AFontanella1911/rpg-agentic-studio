import hashlib
import json
import shutil
import unittest.mock

from test_distribution import MANIFEST, PROFILE, ProjectFixture, snapshot
from tools import bootstrap


def hashes(files):
    return {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}


class Updates(ProjectFixture):
    def setUp(self):
        super().setUp()
        self.history()
        self.later = self.git('rev-parse', 'HEAD')
        self.git('checkout', '-qf', self.rev)
        extra = ['distribution/' + name for name in (
            *bootstrap.ENGINEERING, *bootstrap.MAP_FILES, *bootstrap.WORLD_FILES, *bootstrap.PLAYTEST_FILES, *bootstrap.QA_FILES, bootstrap.PLUGIN_CHECKS,
            'studio/mcp/check_exit.py', 'studio/mcp/gated-exit.md')]
        self.git('rm', '-qr', 'distribution/studio/asset-studio', *extra)
        (self.repo / PROFILE).write_text('old')
        self.old = self.commit('005')
        self.git('checkout', self.rev, '--', 'distribution/studio/asset-studio', PROFILE, *extra)
        self.middle = self.commit('006')
        (self.repo / PROFILE).write_text('new')
        self.target = self.commit('006.1')
        (self.repo / PROFILE).write_text('future')
        self.future = self.commit('future')
        (self.repo / PROFILE).write_text('dirty')
        self.new = dict(self.sources, **{PROFILE: b'new'})
        self.original = {k: v for k, v in self.sources.items()
                         if k in bootstrap.LAYOUT_005}
        self.original[PROFILE] = b'old'
        self.manifest = self.game / MANIFEST
        self.seed(self.old, self.original)

    def commit(self, label):
        self.git('commit', '-qam', label)
        return self.git('rev-parse', 'HEAD')

    def seed(self, revision, files):
        for name, data in files.items():
            path = self.game / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.manifest.parent.mkdir(exist_ok=True)
        self.manifest.write_text(json.dumps(dict(revision=revision, files=hashes(files))))

    def test_ac1_offline(self):
        shutil.rmtree(self.repo / '.git')
        self.cli('check')
        for change in ('missing', 'unsafe', 'hash'):
            table = hashes(self.original)
            if change == 'missing':
                del table[PROFILE]
            elif change == 'unsafe':
                table['../outside'] = table.pop(PROFILE)
            else:
                table[PROFILE] = 'invalid'
            self.manifest.write_text(json.dumps(dict(revision=self.old, files=table)))
            self.cli('check', MANIFEST)
        self.seed(self.middle, self.sources)
        self.cli('check')

    def test_ac2_preview(self):
        out = self.cli('preview-update', rev=self.target)
        for token in (self.old, self.target, 'add studio/asset-studio/app.js',
                      'change ' + PROFILE, 'unchanged AGENTS.md', 'change ' + MANIFEST):
            self.assertIn(token, out)
        self.cli('preview-update', 'unavailable', '0'*40)
        self.cli('preview-update', 'descendant', self.later)
        self.seed(self.old, dict(self.original, **{PROFILE: b'forged'}))
        self.cli('preview-update', PROFILE, self.target)
        self.seed(self.target, self.original)
        self.cli('preview-update', MANIFEST, self.future)

    def test_ac3_conflicts(self):
        self.cli('preview-update', rev=self.target)
        path = self.game / PROFILE
        path.write_text('local')
        self.cli('update', PROFILE, self.target)
        path.unlink()
        self.cli('update', PROFILE, self.target)
        path.write_bytes(b'old')
        folder = self.game / 'studio/asset-studio'
        folder.symlink_to(self.repo)
        self.cli('update', 'symbolic link', self.target)
        folder.unlink()
        folder.mkdir()
        (folder / 'app.js').write_text('keep')
        self.cli('update', 'app.js', self.target)
        shutil.rmtree(folder)
        self.manifest.write_text('{}')
        self.cli('update', MANIFEST, self.target)
        self.seed(self.old, self.original)
        (self.game / 'data/System.json').write_text('{')
        self.cli('update', 'System.json', self.target)

    def test_ac4_apply(self):
        for start, files, end, expected in [
                (self.old, self.original, self.target, self.new),
                (self.middle, self.sources, self.target, self.new),
                (self.target, self.new, self.future, dict(self.new, **{PROFILE: b'future'}))]:
            self.seed(start, files)
            before = snapshot(self.game)
            self.cli('update', rev=end)
            for name, data in expected.items():
                self.assertEqual((self.game / name).read_bytes(), data)
            self.assertEqual(json.loads(self.manifest.read_text()),
                             dict(revision=end, files=hashes(expected)))
            after = snapshot(self.game)
            for name in before.keys() - files.keys() - {MANIFEST}:
                self.assertEqual(after[name], before[name])
            self.cli('check')
            def stamps():
                return [(p, p.stat().st_ino, p.stat().st_mtime_ns)
                        for p in sorted(self.game.rglob('*'))]
            saved = stamps()
            self.cli('update', rev=end)
            self.assertEqual(stamps(), saved)

    def test_ac5_recovery(self):
        backup = self.base / 'backup'
        shutil.copytree(self.game, backup)
        real_write = bootstrap.write_update

        def interrupt(*args):
            if write.call_count == 2:
                raise OSError('disk full')
            real_write(*args)

        with unittest.mock.patch.object(bootstrap, 'ROOT', self.repo), \
             unittest.mock.patch.object(bootstrap, 'write_update',
                                        side_effect=interrupt) as write:
            with self.assertRaisesRegex(ValueError, 'disk full') as error:
                bootstrap.update(self.game, self.target, True)
            self.assertEqual(write.call_count, 2)
            self.assertNotEqual(snapshot(self.game), snapshot(backup))
            for call in write.call_args_list:
                self.assertIn(call.args[1], str(error.exception))
        self.assertEqual(self.manifest.read_bytes(), (backup / MANIFEST).read_bytes())
        self.game.rename(self.base / 'interrupted')
        shutil.copytree(backup, self.game)
        self.cli('check')
