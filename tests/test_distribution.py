import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

QA_FILES = ('studio/qa/review.py', 'studio/qa/README.md', 'studio/templates/qa-plan.json')
CHARACTER_FILES = ('studio/asset-studio/characters.html', 'studio/asset-studio/characters.js',
                   'studio/asset-studio/modular.py')
PLAYTEST_FILES = ('.agents/skills/playtest-mz/SKILL.md', 'studio/playtest/run.py',
                  'studio/playtest/driver.cjs', 'studio/playtest/example.json')
WORLD_FILES = ('.agents/skills/world-state/SKILL.md', 'studio/world-state/README.md',
               'studio/world-state/world_state.py', 'studio/world-state/mz.py',
               'studio/world-state/example.json')
ROOT = Path(__file__).resolve().parents[1]
SCRIPT = '.agents/skills/validate-mz-project/scripts/validate.py'
PROFILE = '.codex/agents/qa-engineer.toml'
MANIFEST = '.studio/manifest.json'


def snapshot(root):
    return {str(p.relative_to(root)): ('link' if p.is_symlink() else
            p.read_bytes() if p.is_file() else None) for p in root.rglob('*')}


class ProjectFixture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.game = self.base / 'my game'
        self.repo = self.base / 'studio'
        self.repo.mkdir()
        (self.game / 'data').mkdir(parents=True)
        for name, value in [('game.rmmzproject', 'MZ'), ('data/System.json', '{}'),
                            ('data/MapInfos.json', '[null,{"id":1}]'),
                            ('data/Map001.json', '{}'), ('.notes', 'keep')]:
            (self.game / name).write_text(value)
        self.sources = {}

    def git(self, *args):
        return subprocess.check_output(['git', '-c', 'user.name=Test', '-c',
            'user.email=test@example.invalid', '-c', 'commit.gpgsign=false', *args],
            cwd=self.repo, text=True).strip()

    def history(self):
        for folder in ('distribution', '.codex/agents', 'tools'):
            shutil.copytree(ROOT / folder, self.repo / folder)
        self.git('init', '-q')
        self.git('commit', '--allow-empty', '-qm', 'empty')
        self.empty = self.git('rev-parse', 'HEAD')
        for name in (*QA_FILES, *CHARACTER_FILES, *PLAYTEST_FILES, *WORLD_FILES, 'studio/maps/maps.py', 'studio/maps/mz.py', 'studio/maps/README.md',
                     'AGENTS.md', 'studio/docs/starting-a-project.md',
                     'studio/templates/architecture.md', '.agents/skills/game-engineering/SKILL.md',
                     'studio/templates/project-brief.md', SCRIPT,
                     '.agents/skills/validate-mz-project/SKILL.md',
                     'studio/mcp/check_exit.py', 'studio/mcp/gated-exit.md',
                     'studio/asset-studio/index.html',
                     'studio/asset-studio/app.js',
                     'studio/asset-studio/app.css',
                     'studio/asset-studio/server.py',
                     'studio/asset-studio/studio.py',
                     'studio/asset-studio/requirements.txt',
                     'studio/asset-studio/README.md',
                     '.agents/skills/discover-resources/SKILL.md',
                     '.agents/skills/discover-resources/scripts/plugin_checks.py',
                     PROFILE, '.codex/agents/rpg-maker-engineer.toml', '.codex/config.toml',
                     'studio/mcp/package.json', 'studio/mcp/package-lock.json',
                     'studio/mcp/launch.py', 'studio/mcp/map_guard.py', 'studio/mcp/README.md', 'studio/mcp/.gitignore'):
            folder = self.repo if name.startswith('.codex/agents/') else self.repo / 'distribution'
            self.sources[name] = (folder / name).read_bytes()
        (self.repo / 'distribution/mcp.js').write_text('excluded')
        (self.repo / 'AGENTS.md').write_text('studio only')
        self.git('add', '-f', '.')
        self.git('commit', '-qm', 'A')
        self.rev = self.git('rev-parse', 'HEAD')
        (self.repo / PROFILE).write_text('B')
        self.git('commit', '-qam', 'B')
        (self.repo / PROFILE).write_text('dirty')

    def invoke(self, script, *args, error=None):
        before = snapshot(self.base)
        result = subprocess.run([sys.executable, script, *args], cwd=self.game,
                                capture_output=True, text=True)
        out = result.stdout + result.stderr
        self.assertNotIn('Traceback', out)
        if error is not None:
            self.assertNotEqual(result.returncode, 0, out)
            self.assertIn(error, out)
        else:
            self.assertEqual(result.returncode, 0, out)
        if not {'install', 'update'}.intersection(args) or error is not None:
            self.assertEqual(before, snapshot(self.base))
        return out

    def cli(self, op, error=None, rev=None):
        args = [] if op == 'check' else ['--revision', rev or self.rev]
        return self.invoke(self.repo / 'tools/bootstrap.py', op, self.game, *args, error=error)


class Distribution(ProjectFixture):
    def test_qa_upgrade_from_013(self):
        self.history()
        self.git('checkout', '-qf', self.rev)
        self.git('rm', *['distribution/' + f for f in QA_FILES])
        self.git('commit', '-qm', '013')
        old = self.git('rev-parse', 'HEAD')
        self.git('checkout', self.rev, '--', 'distribution')
        self.git('commit', '-qm', '014')
        new = self.git('rev-parse', 'HEAD')
        self.cli('install', rev=old)
        self.cli('preview-update', rev=new)
        self.cli('update', rev=new)
        self.cli('check')
        for f in (*QA_FILES, *PLAYTEST_FILES, *CHARACTER_FILES):
            self.assertEqual((self.game / f).read_bytes(), self.sources[f])
        (self.game / PROFILE).write_text('local edit')
        self.cli('check', PROFILE)

    def test_character_upgrade_preserves_playtests(self):
        self.history()
        self.git('checkout', '-qf', self.rev)
        self.git('rm', *['distribution/' + f for f in (*QA_FILES, *CHARACTER_FILES)])
        self.git('commit', '-qm', '011.1')
        old = self.git('rev-parse', 'HEAD')
        self.git('checkout', self.rev, '--', 'distribution')
        self.git('commit', '-qm', '013')
        new = self.git('rev-parse', 'HEAD')
        self.cli('install', rev=old)
        self.cli('update', rev=new)
        self.cli('check')
        for f in (*PLAYTEST_FILES, *CHARACTER_FILES):
            self.assertEqual((self.game / f).read_bytes(), self.sources[f])

    def test_ac1(self):
        script = ROOT / 'distribution' / SCRIPT
        self.invoke(script, '.')
        for name, value in [('game.rmmzproject', None), ('data/System.json', '{'),
                            ('data/MapInfos.json', '[{"id":true}]'),
                            ('data/Map001.json', None), ('data/Map001.json', '{')]:
            path = self.game / name
            old = path.read_bytes()
            path.unlink() if value is None else path.write_text(value)
            self.invoke(script, '.', error=name)
            path.write_bytes(old)

    def test_ac2(self):
        self.history()
        out = self.cli('preview')
        self.assertEqual(set(out.splitlines()), {*self.sources, MANIFEST, self.rev})
        for rev in (self.empty, '0'*40, 'HEAD'):
            self.cli('preview', 'revision', rev)

    def test_ac3(self):
        self.history()
        for name in ('AGENTS.md', '.codex', '.codex/config.toml', 'studio', MANIFEST):
            path = self.game / name
            path.parent.mkdir(exist_ok=True)
            if name == '.codex':
                path.symlink_to(self.repo)
            else:
                path.write_text('keep')
            self.cli('preview', name)
            self.cli('install', name)
            path.unlink()
        (self.game / 'data/System.json').unlink()
        self.cli('install', 'data/System.json')

    def test_ac4(self):
        self.history()
        before = snapshot(self.game)
        self.cli('install')
        after = snapshot(self.game)
        manifest = json.loads(after.pop(MANIFEST))
        self.assertEqual(manifest, {'revision': self.rev, 'files': {
            p: hashlib.sha256(b).hexdigest() for p, b in self.sources.items()}})
        self.assertEqual({k:v for k,v in after.items() if v is not None},
                         {**{k:v for k,v in before.items() if v is not None}, **self.sources})
        self.cli('install', MANIFEST)

    def test_ac5(self):
        self.history()
        self.cli('install')
        self.cli('check')
        (self.game / PROFILE).unlink()
        (self.game / 'AGENTS.md').write_text('local')
        self.assertIn(PROFILE, self.cli('check', 'AGENTS.md'))
        path = self.game / MANIFEST
        data = json.loads(path.read_text())
        data['files']['../outside'] = '0'*64
        for bad in (json.dumps(data), '{', '{}'):
            path.write_text(bad)
            self.cli('check', MANIFEST)
        path.unlink()
        self.cli('check', MANIFEST)

    def test_ac6(self):
        self.history()
        self.cli('install')
        shutil.rmtree(self.repo)
        for doc in self.game.rglob('*.md'):
            for link in re.findall(r'\]\((.*?)\)', doc.read_text()):
                target = (doc.parent / link).resolve()
                self.assertIn(self.game.resolve(), target.parents)
                self.assertTrue(target.is_file(), link)
        self.invoke(SCRIPT, '.')
        (self.game / 'data/Map001.json').unlink()
        self.invoke(SCRIPT, '.', error='data/Map001.json')
